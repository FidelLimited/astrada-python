"""Path templates (astrada/_path_template.py), the form the route tables keep: the sandbox-only
routes, the idempotent routes, the staff-only banking operations and the mock's routes. Each case
is one the regular expressions they replace (``^/a/[^/]+$``) decided the same way."""

import pytest

from astrada._path_template import PathTemplate


@pytest.mark.parametrize("template, path, fits", [
    ("/subaccounts", "/subaccounts", True),
    ("/subaccounts", "/subaccounts/", False),  # a trailing slash is one more segment
    ("/subaccounts", "subaccounts", False),
    ("/subaccounts", "/subaccounts/x", False),
    ("/subaccounts", "/Subaccounts", False),  # literal text is compared as is
    ("/subaccounts", "", False),
    ("/subaccounts/{subaccountId}", "/subaccounts/3f2b8c1e", True),
    ("/subaccounts/{subaccountId}", "/subaccounts/", False),  # a parameter is never empty
    ("/subaccounts/{subaccountId}", "/subaccounts/a/b", False),  # nor more than one segment
    ("/subaccounts/{subaccountId}", "/subaccounts/a%2Fb", True),  # an encoded slash is one segment
    ("/subaccounts/{subaccountId}", "/subaccounts/{x}", True),
    ("/subaccounts/{subaccountId}/team-link", "/subaccounts/s1/team-link", True),
    ("/subaccounts/{subaccountId}/team-link", "/subaccounts/s1/team-links", False),
    ("/subaccounts/{subaccountId}/team-link", "/subaccounts//team-link", False),
    ("/jobs/{jobId}:cancel", "/jobs/j1:cancel", True),
    ("/jobs/{jobId}:cancel", "/jobs/a:b:cancel", True),  # the parameter takes what the literal leaves
    ("/jobs/{jobId}:cancel", "/jobs/:cancel", False),
    ("/jobs/{jobId}:cancel", "/jobs/j1:cancelled", False),
    ("/jobs/{a}-{b}", "/jobs/x-y-z", True),
    ("/jobs/{a}-{b}", "/jobs/x-", False),
    ("/simulate/ingestion/amex-gl", "/simulate/ingestion/amex.gl", False),  # "." is not a wildcard
    ("/a.b", "/axb", False),
    ("/a/{x", "/a/{x", True),  # a "{" with no "}" in its segment is literal text
    ("/a/{x", "/a/yx", False),
    ("/a/x}", "/a/x}", True),
    ("/a/{}", "/a/{}", True),  # nor is an empty name a parameter
    ("/a/{}", "/a/x", False),
])
def test_a_path_fits_segment_by_segment(template, path, fits):
    assert PathTemplate(template).match(path) is fits


def test_a_template_reads_as_it_was_written():
    template = PathTemplate("/subaccounts/{subaccountId}")
    assert template.template == "/subaccounts/{subaccountId}"
    assert repr(template) == "PathTemplate('/subaccounts/{subaccountId}')"
    assert template == PathTemplate("/subaccounts/{subaccountId}") != PathTemplate("/subaccounts")
    assert len({template, PathTemplate("/subaccounts/{subaccountId}")}) == 1


def test_the_route_tables_are_templates_that_fit_their_own_paths():
    from astrada import webhooks
    from astrada._idempotent_routes import IDEMPOTENT_ROUTES
    from astrada._sandbox_routes import SANDBOX_ROUTES
    from astrada.banking._staff_only import OPERATIONS, operation
    from astrada.testing import MockAstrada

    tables = [SANDBOX_ROUTES] + list(IDEMPOTENT_ROUTES.values())
    for routes in tables:
        for _, template in routes:
            assert isinstance(template, PathTemplate)
            sample = "/".join("x1" if "{" in s else s for s in template.template.split("/"))
            assert template.match(sample) and not template.match(sample + "/"), template
    for op in OPERATIONS:
        sample = "/".join("x1" if "{" in s else s for s in op["path"].split("/"))
        assert operation(op["method"], "https://h/v1" + sample, "https://h/v1") is op
        assert operation(op["method"], "https://h/v1" + sample + "/extra", "https://h/v1") is not op
    for route in MockAstrada().routes:
        assert isinstance(route.pattern, PathTemplate)
    assert webhooks._CARDHOLDER.match("/cards/c1/cardholder")
