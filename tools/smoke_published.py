"""Checks an installed astrada package: the version it reports, that it is the installed copy (not
a checkout), and that it reads one recorded real API response.

    VERSION=3.0.1 python -I tools/smoke_published.py test/recorded/GET_transaction-messages_id.200.json

publish.yml runs it on the version PyPI serves after publishing, in a clean virtualenv outside the
checkout; build.yml runs it on every pull request against a wheel built from the pull request, so
the script is proven before a publish depends on it. Run it with ``-I`` from outside the checkout,
so ``import astrada`` finds the installed package.
"""

import json
import os
import sys


def main(recorded: str) -> None:
    import astrada
    from astrada.testing import MockAstrada

    expected = os.environ["VERSION"]
    if astrada.__version__ != expected:
        sys.exit("The installed astrada is %s, not %s" % (astrada.__version__, expected))
    if not astrada.__file__.startswith(sys.prefix):
        sys.exit("astrada was imported from %s, not the installed package" % astrada.__file__)
    with open(recorded, encoding="utf-8") as recorded_file:
        body = json.load(recorded_file)["body"]
    with MockAstrada() as mock:
        mock.respond("get_transaction_message", body=body)
        message = mock.client.transaction_messages.get(body["id"])
    if str(message.id) != body["id"]:
        sys.exit("The installed astrada read %r from the recorded response" % (message,))
    print("astrada", astrada.__version__, "read", body["id"])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: VERSION=<version> python -I smoke_published.py RECORDED_JSON")
    main(sys.argv[1])
