# coding: utf-8
"""The resource namespaces of :class:`astrada.Astrada`. Hand-written; not generated.

Each namespace (``client.subaccounts``, ``client.cards``, ``client.bank_links`` and the rest) has
short method names (``list``, ``list_all``, ``get``, ``create``, ``update``, ``delete``), takes ids
as ``str`` or ``UUID`` and filters as keyword-only arguments, and returns the API's models. Every
list returns a :class:`Page` (``items``, ``has_more``, ``next_cursor``); ``list_all`` goes through
every page (one request per page: a ``correlation_id=`` given to ``list_all`` is sent on each of
them; without one each page gets its own). The names come from the vocabulary table shared by the three Astrada SDKs
(``vocabulary.json``).

The methods of the generated API classes (``client.subaccounts.list_subaccounts`` and so on) still
work on each namespace in 3.0, with a ``DeprecationWarning``.
"""

import warnings
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from typing import (
    Any, Callable, Dict, Generic, Iterator, List, Mapping, Optional, Set, Tuple, Type, TypeVar,
    Union,
)
from uuid import UUID

from astrada.api.bin_lookup_api import BinLookupApi
from astrada.api.card_api import CardApi
from astrada.api.card_subscription_api import CardSubscriptionApi
from astrada.api.card_verification_api import CardVerificationApi
from astrada.api.enrollment_links_api import EnrollmentLinksApi
from astrada.api.enrollment_methods_api import EnrollmentMethodsApi
from astrada.api.network_bulk_enrollments_api import NetworkBulkEnrollmentsApi
from astrada.api.network_bulk_feeds_api import NetworkBulkFeedsApi
from astrada.api.subaccounts_api import SubaccountsApi
from astrada.api.transaction_messages_api import TransactionMessagesApi
from astrada.api.transactions_api import TransactionsApi
from astrada.api.webhooks_api import WebhooksApi
from astrada.banking.api.bank_accounts_api import BankAccountsApi
from astrada.banking.api.bank_links_api import BankLinksApi
from astrada.banking.api.bank_subscriptions_api import BankSubscriptionsApi
from astrada.banking.api.bank_transactions_api import BankTransactionsApi
from astrada.banking.api.transaction_matches_api import TransactionMatchesApi
from astrada.banking import models as bm
from astrada import models as m
from astrada import _correlation
from astrada import _idempotency
from astrada import _response_check
from astrada import related as _related
from astrada.exceptions import ApiValueError
from astrada.pagination import _items, _next_params

T = TypeVar("T")
M = TypeVar("M")

Id = Union[str, UUID]
"""An id: a ``str`` or a ``UUID``."""

Body = Mapping[str, Any]
"""A request body as JSON names (``{"subaccountId": ...}``), the form the API reference shows."""


@dataclass(frozen=True)
class Page(Generic[T]):
    """One page of a list.

    :ivar items: the page's items
    :ivar has_more: True when another page follows
    :ivar next_cursor: pass it as ``cursor=`` to get the next page; None on the last page. It comes
        from the API's next-page link (for lists that page by offset it is that offset, as a string)
    :ivar raw: the list model the API answered with, for its other fields (``_links``,
        ``totalItems``)
    """

    items: List[T]
    has_more: bool
    next_cursor: Optional[str]
    raw: Any = field(default=None, repr=False, compare=False)

    def __iter__(self) -> Iterator[T]:
        return iter(self.items)

    def __len__(self) -> int:
        return len(self.items)


def _page(raw: Any) -> "Page[Any]":
    following = _next_params(raw)
    cursor: Optional[str] = None
    if following:
        value = following.get("cursor", following.get("offset"))
        cursor = None if value is None else str(value)
    items = list(_items(raw) or [])
    return Page(items=items, has_more=cursor is not None, next_cursor=cursor, raw=raw)


def _every(fetch: Callable[[Optional[str]], "Page[T]"]) -> Iterator[T]:
    """Every item, page after page; stops if the API points back at a page already read."""
    cursor: Optional[str] = None
    seen: Set[str] = set()
    while True:
        page = fetch(cursor)
        yield from page.items
        if not page.has_more or page.next_cursor is None or page.next_cursor in seen:
            return
        seen.add(page.next_cursor)
        cursor = page.next_cursor


def _uuid(name: str, value: Optional[Id]) -> Optional[UUID]:
    """``value`` as a UUID; an invalid id raises ApiValueError naming the argument."""
    if value is None or isinstance(value, UUID):
        return value
    if isinstance(value, str):
        try:
            return UUID(value)
        except ValueError:
            pass
    raise ApiValueError("%s must be a UUID (a str or uuid.UUID), got %r" % (name, value))


def _id(name: str, value: Id) -> UUID:
    result = _uuid(name, value)
    if result is None:
        raise ApiValueError("%s is required" % name)
    return result


def _offset(cursor: Optional[str], offset: Optional[int]) -> Optional[int]:
    if offset is not None:
        return offset
    if cursor is None:
        return None
    try:
        return int(cursor)
    except ValueError:
        raise ApiValueError("this list pages by offset: pass the next_cursor of its previous page, "
                            "got %r" % (cursor,)) from None


def _required_fields(model: type) -> List[str]:
    """The JSON names of a model's required fields."""
    return [f.alias or n for n, f in model.model_fields.items() if f.is_required()]  # type: ignore[attr-defined]


def _from_dict(model: Type[M], value: Mapping[str, Any], name: str) -> M:
    """``model.from_dict`` for a request body: a required top-level field that is missing or None
    raises ApiValueError naming it (the rule of the three SDKs), and any other field that is wrong
    is named by its JSON path."""
    data = dict(value)
    for key in _required_fields(model):
        if data.get(key) is None:
            raise ApiValueError("%s.%s is required" % (name, key))
    try:
        built = model.from_dict(data)  # type: ignore[attr-defined]
    except (ValueError, TypeError) as error:  # pydantic's ValidationError is a ValueError
        field, problem = _response_check.locate(data, model.__name__, _all_models(model), error)
        raise ApiValueError("%s%s: %s" % (name, "." + field if field else "", problem)) from None
    if built is None:
        raise ApiValueError("%s is empty" % name)
    return built  # type: ignore[no-any-return, unused-ignore]


def _all_models(model: type) -> Any:
    """The models module that defines ``model`` (the card or the Banking API's)."""
    return bm if model.__module__.startswith("astrada.banking.") else m


def _body(model: Type[M], value: Any, name: str = "params") -> M:
    """A request model from the model itself or from a dict of JSON names. A required field left
    out of the dict, or a value of the wrong type, raises ApiValueError naming it."""
    if isinstance(value, model):
        return value
    if isinstance(value, Mapping):
        return _from_dict(model, value, name)
    if value is None:
        raise ApiValueError("%s is required: a %s or a dict of its JSON fields" % (name, model.__name__))
    raise ApiValueError("%s must be a %s or a dict of its JSON fields, got %s"
                        % (name, model.__name__, type(value).__name__))


def _text(name: str, value: Any) -> str:
    """A required string parameter: missing or empty raises ApiValueError naming it."""
    if not isinstance(value, str) or not value:
        raise ApiValueError("%s is required (a non-empty string), got %r" % (name, value))
    return value


def _one_of(wrapper: Type[M], value: Any, variants: Tuple[type, ...]) -> M:
    """A oneOf request wrapper from one of its variants, the wrapper, or a dict."""
    if isinstance(value, wrapper):
        return value
    if isinstance(value, variants):
        return wrapper(value)  # type: ignore[call-arg]
    if isinstance(value, Mapping):
        try:
            return wrapper.from_dict(dict(value))  # type: ignore[attr-defined, no-any-return, unused-ignore]
        except (ValueError, TypeError) as error:
            # A clear error in every case (a body with a discriminator went through _variant):
            # the dict has one variant's required fields but a wrong value: that field is named;
            # it fits more than one variant: say so; it fits none: name each variant's fields;
            # anything else: the wrapper's own error.
            complete = [v for v in variants
                        if all(value.get(key) is not None for key in _required_fields(v))]
            builds = []
            for variant in complete:
                try:
                    _from_dict(variant, value, "params")
                except ApiValueError:
                    if len(complete) == 1:
                        raise  # the one variant the dict chose: its field is named
                    continue
                builds.append(variant)
            if len(builds) > 1:
                raise ApiValueError("params matches more than one of %s; send the fields of one" % (
                    ", ".join(v.__name__ for v in builds))) from None
            if not complete:
                raise ApiValueError("params needs %s" % " or ".join(
                    '"%s" (%s)' % ('", "'.join(_required_fields(v)), v.__name__) for v in variants)
                ) from None
            raise ApiValueError("params is not a valid %s: %s" % (wrapper.__name__, error)) from None
    if value is None:
        raise ApiValueError("params is required: one of %s or a dict of its JSON fields"
                            % ", ".join(v.__name__ for v in variants))
    raise ApiValueError("params must be one of %s or a dict of its JSON fields, got %s"
                        % (", ".join(v.__name__ for v in variants), type(value).__name__))


def _variant(value: Mapping[str, Any], discriminator: str, variants: Dict[str, type]) -> Any:
    """The variant a oneOf body's discriminator names, built from the dict (missing fields named)."""
    kind = value.get(discriminator)
    if kind is None or kind == "":
        raise ApiValueError("params.%s is required: one of %s" % (discriminator, ", ".join(variants)))
    variant = variants.get(kind)
    if variant is None:
        raise ApiValueError("params.%s must be one of %s, got %r" % (
            discriminator, ", ".join(variants), kind))
    return _from_dict(variant, value, "params")


def _needs_a_variant(operation: str, value: Mapping[str, Any], variants: Tuple[type, ...]) -> None:
    """A oneOf body with no discriminator must have every required field of at least one variant;
    else ApiValueError naming each variant's fields (the TypeScript and Java SDKs' rule and words)."""
    needs = []
    for variant in variants:
        required = _required_fields(variant)
        if all(value.get(key) is not None for key in required):
            return
        needs.append('"%s" (%s)' % ('", "'.join(required), variant.__name__))
    raise ApiValueError("%s: the body needs %s" % (operation, " or ".join(needs)))


def _key(idempotency_key: Optional[str]) -> Optional[Dict[str, str]]:
    """The header for ``idempotency_key=``, checked against the API's rule before sending (a bad key
    would answer 400 IDEMPOTENCY_KEY_INVALID). None or an empty string sends none, so the SDK makes
    one where the operation takes it; any other value is checked, so ``0`` raises like ``42``."""
    if idempotency_key is None or idempotency_key == "":
        return None
    if not _idempotency.valid_key(idempotency_key):
        raise ApiValueError("idempotency_key must be 1 to 255 printable ASCII characters without spaces,"
                            " got %r" % (idempotency_key,))
    return {"Idempotency-Key": idempotency_key}


class _Resource:
    """A namespace over one generated API class. The generated method names still work, with a
    DeprecationWarning."""

    _api: Any

    def __init__(self, api: Any) -> None:
        self._api = api

    def __getattr__(self, name: str) -> Any:
        api = self.__dict__.get("_api")
        if api is None or name.startswith("_") or not hasattr(api, name):
            raise AttributeError("%s has no attribute %r" % (type(self).__name__, name))
        # Every use warns; Python's warnings registry shows it once per calling line by default.
        warnings.warn(
            "%s.%s is the 2.x name; use the 3.0 methods of this namespace (list, get, create "
            "and so on). It is removed in a later major release."
            % (type(self).__name__, name), DeprecationWarning, stacklevel=2)
        return getattr(api, name)

    @property
    def api(self) -> Any:
        """The generated API class under this namespace (for ``*_with_http_info`` methods)."""
        return self._api


class Subaccounts(_Resource):
    """Subaccounts: ``client.subaccounts``."""

    _api: SubaccountsApi

    def list(self, *, limit: Optional[int] = None, cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[m.Subaccount]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_subaccounts(limit=limit, cursor=cursor))

    def list_all(self, *, limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[m.Subaccount]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, limit=limit, cursor=cursor))

    def get(self, subaccount_id: Id, *, correlation_id: Optional[str] = None) -> m.Subaccount:
        with _correlation.use(correlation_id):
            return self._api.get_subaccount(subaccount_id=_id("subaccount_id", subaccount_id))

    def create(self, params: Union[m.SubaccountCreateParams, Body], *,
               idempotency_key: Optional[str] = None, correlation_id: Optional[str] = None) -> m.Subaccount:
        # The body is required (the API refuses a subaccount without name and configurations),
        # though the definition does not mark it so yet (finding E16); the same in TS and Java.
        with _correlation.use(correlation_id):
            body = _body(m.SubaccountCreateParams, params)
            return self._api.create_subaccount(
                subaccount_create_params=body,
                _headers=_key(idempotency_key))

    def update(self, subaccount_id: Id,
               params: Union[m.SubaccountUpdateParams, Body], *, correlation_id: Optional[str] = None) -> m.SubaccountUpdateResult:
        with _correlation.use(correlation_id):
            return self._api.update_subaccount(
                subaccount_id=_id("subaccount_id", subaccount_id),
                subaccount_update_params=_body(m.SubaccountUpdateParams, params))


class Cards(_Resource):
    """Cards: ``client.cards``. Pages by offset."""

    _api: CardApi

    def list(self, *, country: Optional[str] = None, expiry_month: Optional[int] = None,
             expiry_year: Optional[int] = None, subaccount_id: Optional[Id] = None,
             network_bulk_feed_id: Optional[Id] = None, expand: Optional[List[str]] = None,
             limit: Optional[int] = None, cursor: Optional[str] = None,
             offset: Optional[int] = None, correlation_id: Optional[str] = None) -> Page[m.Card]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_cards(
                country=country, expiry_month=expiry_month, expiry_year=expiry_year,
                subaccount_id=_uuid("subaccount_id", subaccount_id),
                network_bulk_feed_id=_uuid("network_bulk_feed_id", network_bulk_feed_id),
                expand=expand, limit=limit, offset=_offset(cursor, offset)))

    def list_all(self, *, country: Optional[str] = None, expiry_month: Optional[int] = None,
                 expiry_year: Optional[int] = None, subaccount_id: Optional[Id] = None,
                 network_bulk_feed_id: Optional[Id] = None, expand: Optional[List[str]] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[m.Card]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, 
            country=country, expiry_month=expiry_month, expiry_year=expiry_year,
            subaccount_id=subaccount_id, network_bulk_feed_id=network_bulk_feed_id, expand=expand,
            limit=limit, cursor=cursor))

    def get(self, card_id: Id, *, expand: Optional[List[str]] = None, correlation_id: Optional[str] = None) -> m.Card:
        with _correlation.use(correlation_id):
            return self._api.get_card(card_id=_id("card_id", card_id), expand=expand)

    def get_cardholder(self, card_id: Id, *, correlation_id: Optional[str] = None) -> m.Cardholder:
        with _correlation.use(correlation_id):
            return self._api.get_cardholder(card_id=_id("card_id", card_id))

    def update_cardholder(self, card_id: Id,
                          params: Union[m.CardholderUpdateParams, Body], *, correlation_id: Optional[str] = None) -> m.Cardholder:
        with _correlation.use(correlation_id):
            return self._api.update_cardholder(
                card_id=_id("card_id", card_id),
                cardholder_update_params=_body(m.CardholderUpdateParams, params))


class CardSubscriptions(_Resource):
    """Card subscriptions: ``client.card_subscriptions``. Pages by offset."""

    _api: CardSubscriptionApi

    def list(self, *, subaccount_id: Optional[Id] = None, card_id: Optional[Id] = None,
             bank_account_id: Optional[Id] = None, state: Optional[str] = None,
             network_bulk_feed_id: Optional[Id] = None, company_id: Optional[str] = None,
             legal_entity_id: Optional[str] = None, legal_entity_name: Optional[str] = None,
             expand: Optional[List[str]] = None, limit: Optional[int] = None,
             cursor: Optional[str] = None, offset: Optional[int] = None, correlation_id: Optional[str] = None) -> Page[m.CardSubscription]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_card_subscriptions(
                subaccount_id=_uuid("subaccount_id", subaccount_id),
                card_id=_uuid("card_id", card_id),
                bank_account_id=_uuid("bank_account_id", bank_account_id), state=state,
                network_bulk_feed_id=_uuid("network_bulk_feed_id", network_bulk_feed_id),
                company_id=company_id, legal_entity_id=legal_entity_id,
                legal_entity_name=legal_entity_name, limit=limit, offset=_offset(cursor, offset),
                expand=expand))

    def list_all(self, *, subaccount_id: Optional[Id] = None, card_id: Optional[Id] = None,
                 bank_account_id: Optional[Id] = None, state: Optional[str] = None,
                 network_bulk_feed_id: Optional[Id] = None, company_id: Optional[str] = None,
                 legal_entity_id: Optional[str] = None, legal_entity_name: Optional[str] = None,
                 expand: Optional[List[str]] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[m.CardSubscription]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, 
            subaccount_id=subaccount_id, card_id=card_id, bank_account_id=bank_account_id,
            state=state, network_bulk_feed_id=network_bulk_feed_id, company_id=company_id,
            legal_entity_id=legal_entity_id, legal_entity_name=legal_entity_name, expand=expand,
            limit=limit, cursor=cursor))

    def get(self, subscription_id: Id, *, expand: Optional[List[str]] = None, correlation_id: Optional[str] = None) -> m.CardSubscription:
        with _correlation.use(correlation_id):
            return self._api.get_card_subscription(
                subscription_id=_id("subscription_id", subscription_id),
                expand=expand)

    def update(self, subscription_id: Id,
               params: Union[m.CardSubscriptionUpdateParams, Body], *, correlation_id: Optional[str] = None) -> m.CardSubscription:
        with _correlation.use(correlation_id):
            return self._api.update_card_subscription(
                subscription_id=_id("subscription_id", subscription_id),
                card_subscription_update_params=_body(m.CardSubscriptionUpdateParams, params))


class CardVerifications(_Resource):
    """Card verifications (3-D Secure): ``client.card_verifications``. One page per card."""

    _api: CardVerificationApi

    def list(self, *, card_id: Id, state: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[m.CardVerification]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_card_verifications(
                card_id=_id("card_id", card_id),
                state=state))

    def list_all(self, *, card_id: Id, state: Optional[str] = None, correlation_id: Optional[str] = None) -> Iterator[m.CardVerification]:
        # The list takes no cursor (one page per card), so a next link could only repeat this page.
        yield from self.list(correlation_id=correlation_id, card_id=card_id, state=state).items

    def get(self, verification_id: Id, *, correlation_id: Optional[str] = None) -> m.CardVerification:
        with _correlation.use(correlation_id):
            return self._api.get_card_verification(
                verification_id=_id("verification_id", verification_id))

    def unlock_attempts(self, params: Union[m.CardVerificationUnlockParams, Body], *, correlation_id: Optional[str] = None) -> m.CardVerificationUnlockResult:
        with _correlation.use(correlation_id):
            return self._api.unlock_card_verification_attempts(
                card_verification_unlock_params=_body(m.CardVerificationUnlockParams, params))


class EnrollmentLinks(_Resource):
    """Enrollment links: ``client.enrollment_links``."""

    _api: EnrollmentLinksApi

    def create(self, params: Union[m.EnrollmentLinkCreateParams, Body], *,
               idempotency_key: Optional[str] = None, correlation_id: Optional[str] = None) -> m.EnrollmentLinkCreateResult:
        with _correlation.use(correlation_id):
            return self._api.create_enrollment_link(
                enrollment_link_create_params=_body(m.EnrollmentLinkCreateParams, params),
                _headers=_key(idempotency_key))

    def create_team_link(self, subaccount_id: Id, *,
                         idempotency_key: Optional[str] = None, correlation_id: Optional[str] = None) -> m.TeamLink:
        with _correlation.use(correlation_id):
            return self._api.create_team_link(
                subaccount_id=_id("subaccount_id", subaccount_id), _headers=_key(idempotency_key))

    def get(self, link_id: Id, *, correlation_id: Optional[str] = None) -> m.EnrollmentLinkDetail:
        with _correlation.use(correlation_id):
            return self._api.get_enrollment_link(link_id=_id("link_id", link_id))

    def list(self, *, subaccount_id: Id, state: Optional[str] = None, limit: Optional[int] = None,
             cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[m.EnrollmentLink]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_enrollment_links(
                subaccount_id=_id("subaccount_id", subaccount_id),
                state=state,
                limit=limit,
                cursor=cursor))

    def list_all(self, *, subaccount_id: Id, state: Optional[str] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[m.EnrollmentLink]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, 
            subaccount_id=subaccount_id, state=state, limit=limit, cursor=cursor))

    def revoke(self, link_id: Id, *, correlation_id: Optional[str] = None) -> m.EnrollmentLink:
        with _correlation.use(correlation_id):
            return self._api.revoke_enrollment_link(link_id=_id("link_id", link_id))


class EnrollmentMethods(_Resource):
    """Enrollment methods: ``client.enrollment_methods``."""

    _api: EnrollmentMethodsApi

    def get(self, params: Union[m.EnrollmentMethodsParams, Body], *, correlation_id: Optional[str] = None) -> m.EnrollmentMethodsResult:
        with _correlation.use(correlation_id):
            return self._api.get_enrollment_methods(
                enrollment_methods_params=_body(m.EnrollmentMethodsParams, params))


class NetworkBulkEnrollments(_Resource):
    """Network bulk enrollments: ``client.network_bulk_enrollments``. The create results are the
    variant itself (check it with ``isinstance``), not a oneOf wrapper."""

    _api: NetworkBulkEnrollmentsApi

    def create(self, params: Union[m.NetworkBulkEnrollmentCreateParams, Body], *,
               idempotency_key: Optional[str] = None, correlation_id: Optional[str] = None) -> Union[m.NetworkBulkEnrollment, m.NetworkBulkEnrollmentSummary]:
        with _correlation.use(correlation_id):
            result = self._api.create_network_bulk_enrollment(
                network_bulk_enrollment_create_params=_body(m.NetworkBulkEnrollmentCreateParams, params),
                _headers=_key(idempotency_key))
            return result.actual_instance  # type: ignore[return-value]

    def create_confirmation(self, params: Union[m.NetworkBulkConfirmationCreateParams, Body], *,
                            idempotency_key: Optional[str] = None, correlation_id: Optional[str] = None) -> Union[m.NetworkBulkConfirmation, m.NetworkBulkConfirmationSummary]:
        with _correlation.use(correlation_id):
            result = self._api.create_network_bulk_confirmation(
                network_bulk_confirmation_create_params=_body(m.NetworkBulkConfirmationCreateParams, params),
                _headers=_key(idempotency_key))
            return result.actual_instance  # type: ignore[return-value]

    def get(self, network_bulk_enrollment_id: Id, *, correlation_id: Optional[str] = None) -> m.NetworkBulkEnrollment:
        with _correlation.use(correlation_id):
            return self._api.get_network_bulk_enrollment(
                network_bulk_enrollment_id=_id("network_bulk_enrollment_id", network_bulk_enrollment_id))

    def get_open(self, *, subaccount_id: Id, network: str, bin: str, correlation_id: Optional[str] = None) -> m.NetworkBulkEnrollmentOpen:
        with _correlation.use(correlation_id):
            return self._api.get_open_network_bulk_enrollment(
                subaccount_id=_id("subaccount_id", subaccount_id),
                network=_text("network", network),
                bin=_text("bin", bin))


NetworkBulkFeedCreate = Union[
    m.NetworkBulkFeedCreateAmex, m.NetworkBulkFeedCreateMastercard, m.NetworkBulkFeedCreateVisa,
    m.NetworkBulkFeedCreateParams, Body,
]


class NetworkBulkFeeds(_Resource):
    """Network bulk feeds: ``client.network_bulk_feeds``. Pages by offset. ``create`` takes the
    network's own params class (or a dict), not the oneOf wrapper."""

    _api: NetworkBulkFeedsApi

    def create(self, params: NetworkBulkFeedCreate, *,
               idempotency_key: Optional[str] = None, correlation_id: Optional[str] = None) -> m.NetworkBulkFeeds:
        with _correlation.use(correlation_id):
            if isinstance(params, Mapping):
                # The definition's discriminator (network) picks the variant, then its fields are
                # checked: a missing one is named before anything is sent.
                params = _variant(params, "network", {
                    "AMEX": m.NetworkBulkFeedCreateAmex,
                    "MASTERCARD": m.NetworkBulkFeedCreateMastercard,
                    "VISA": m.NetworkBulkFeedCreateVisa})
            body = _one_of(m.NetworkBulkFeedCreateParams, params, (
                m.NetworkBulkFeedCreateAmex, m.NetworkBulkFeedCreateMastercard,
                m.NetworkBulkFeedCreateVisa))
            return self._api.create_network_bulk_feed(
                network_bulk_feed_create_params=body,
                _headers=_key(idempotency_key))

    def get(self, network_bulk_feed_id: Id, *, correlation_id: Optional[str] = None) -> m.NetworkBulkFeeds:
        with _correlation.use(correlation_id):
            return self._api.get_network_bulk_feed(
                network_bulk_feed_id=_id("network_bulk_feed_id", network_bulk_feed_id))

    def list(self, *, network_reference: Optional[str] = None,
             subaccount_id: Optional[Id] = None, limit: Optional[int] = None,
             cursor: Optional[str] = None, offset: Optional[int] = None, correlation_id: Optional[str] = None) -> Page[m.NetworkBulkFeeds]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_network_bulk_feeds(
                network_reference=network_reference,
                subaccount_id=_uuid("subaccount_id", subaccount_id), limit=limit,
                offset=_offset(cursor, offset)))

    def list_all(self, *, network_reference: Optional[str] = None,
                 subaccount_id: Optional[Id] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[m.NetworkBulkFeeds]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, 
            network_reference=network_reference, subaccount_id=subaccount_id, limit=limit,
            cursor=cursor))

    def update(self, network_bulk_feed_id: Id,
               params: Union[m.NetworkBulkFeedUpdateParams, Body], *, correlation_id: Optional[str] = None) -> m.NetworkBulkFeeds:
        with _correlation.use(correlation_id):
            return self._api.update_network_bulk_feed(
                network_bulk_feed_id=_id("network_bulk_feed_id", network_bulk_feed_id),
                network_bulk_feed_update_params=_body(m.NetworkBulkFeedUpdateParams, params))


def _created_key(message: m.TransactionMessage) -> Tuple[int, float]:
    """Sort key: by ``created_date_time``; a message whose time cannot be read goes last. The field
    is in UTC, so a value without an offset is read as UTC."""
    created = getattr(message, "created_date_time", None)
    if not isinstance(created, datetime):
        return (1, 0.0)
    if created.tzinfo is None or created.utcoffset() is None:
        created = created.replace(tzinfo=timezone.utc)
    return (0, created.timestamp())


def _sorted_by_created(messages: List[m.TransactionMessage]) -> List[m.TransactionMessage]:
    """``messages`` sorted by ``created_date_time``, oldest first; a message whose time cannot be
    read goes last, and messages with the same time keep their order."""
    return sorted(messages, key=_created_key)


class Transactions(_Resource):
    """Transactions: ``client.transactions``. Amounts are in major units (12.34 is 12.34 in the
    currency)."""

    _api: TransactionsApi

    def __init__(self, api: Any, messages_api: Optional[TransactionMessagesApi] = None) -> None:
        super().__init__(api)
        self._messages: Optional[TransactionMessages] = (
            TransactionMessages(messages_api) if messages_api is not None else None)

    def get(self, transaction_id: Id, *, expand: Optional[List[str]] = None, correlation_id: Optional[str] = None) -> m.Transaction:
        with _correlation.use(correlation_id):
            return self._api.get_transaction(
                transaction_id=_id("transaction_id", transaction_id),
                expand=expand)

    def list(self, *, transaction_message_id: Optional[Id] = None,
             subaccount_id: Optional[Id] = None, card_id: Optional[Id] = None,
             network_bulk_feed_id: Optional[Id] = None, company_id: Optional[str] = None,
             legal_entity_id: Optional[str] = None, legal_entity_name: Optional[str] = None,
             order: Optional[str] = None, expand: Optional[List[str]] = None,
             limit: Optional[int] = None, cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[m.Transaction]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_transactions(
                transaction_message_id=_uuid("transaction_message_id", transaction_message_id),
                subaccount_id=_uuid("subaccount_id", subaccount_id), cursor=cursor,
                card_id=_uuid("card_id", card_id),
                network_bulk_feed_id=_uuid("network_bulk_feed_id", network_bulk_feed_id),
                company_id=company_id, legal_entity_id=legal_entity_id,
                legal_entity_name=legal_entity_name, limit=limit, order=order, expand=expand))

    def list_all(self, *, transaction_message_id: Optional[Id] = None,
                 subaccount_id: Optional[Id] = None, card_id: Optional[Id] = None,
                 network_bulk_feed_id: Optional[Id] = None, company_id: Optional[str] = None,
                 legal_entity_id: Optional[str] = None, legal_entity_name: Optional[str] = None,
                 order: Optional[str] = None, expand: Optional[List[str]] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[m.Transaction]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, 
            transaction_message_id=transaction_message_id, subaccount_id=subaccount_id,
            card_id=card_id, network_bulk_feed_id=network_bulk_feed_id, company_id=company_id,
            legal_entity_id=legal_entity_id, legal_entity_name=legal_entity_name, order=order,
            expand=expand, limit=limit, cursor=cursor))

    def messages(self, transaction: _related.TransactionLike, *, correlation_id: Optional[str] = None) -> List[m.TransactionMessage]:
        """The transaction's messages, read one at a time (one ``GET /transaction-messages/{id}``
        per id that :func:`astrada.message_ids` finds in ``_links.messages``, which stays clear of
        rate limits), sorted by ``created_date_time``, oldest first. A message whose time cannot be
        read goes last; messages with the same time keep their link order. An error from a read is
        raised as it is. A link with no readable id is skipped and makes no call, so the result can
        hold fewer messages than ``_links.messages`` has links. Needs the
        ``transaction-messages:read`` scope."""
        if self._messages is None:
            raise ApiValueError("this Transactions namespace has no transaction messages API: use "
                                "client.transactions on an astrada.Astrada client")
        read = self._messages
        found = [read.get(message_id, correlation_id=correlation_id)
                 for message_id in _related.message_ids(transaction)]
        return _sorted_by_created(found)


class TransactionMessages(_Resource):
    """Transaction messages: ``client.transaction_messages``."""

    _api: TransactionMessagesApi

    def get(self, transaction_message_id: Id, *, correlation_id: Optional[str] = None) -> m.TransactionMessage:
        with _correlation.use(correlation_id):
            return self._api.get_transaction_message(
                transaction_message_id=_id("transaction_message_id", transaction_message_id))

    def get_raw(self, transaction_message_id: Id, *, correlation_id: Optional[str] = None) -> m.RawTransactionMessage:
        with _correlation.use(correlation_id):
            return self._api.get_raw_transaction_message(
                transaction_message_id=_id("transaction_message_id", transaction_message_id))


class Webhooks(_Resource):
    """Webhook endpoints: ``client.webhooks``. To receive deliveries, see
    :class:`astrada.WebhookHandler`."""

    _api: WebhooksApi

    def create(self, params: Union[m.WebhookCreateParams, Body], *,
               idempotency_key: Optional[str] = None, correlation_id: Optional[str] = None) -> m.WebhookCreateResult:
        with _correlation.use(correlation_id):
            return self._api.create_webhook(
                webhook_create_params=_body(m.WebhookCreateParams, params),
                _headers=_key(idempotency_key))

    def get(self, webhook_id: Id, *, correlation_id: Optional[str] = None) -> m.Webhook:
        with _correlation.use(correlation_id):
            return self._api.get_webhook(webhook_id=_id("webhook_id", webhook_id))

    def list(self, *, subaccount_id: Optional[Id] = None, limit: Optional[int] = None,
             cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[m.Webhook]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_webhooks(
                subaccount_id=_uuid("subaccount_id", subaccount_id), limit=limit, cursor=cursor))

    def list_all(self, *, subaccount_id: Optional[Id] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[m.Webhook]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, subaccount_id=subaccount_id, limit=limit, cursor=cursor))

    def update(self, webhook_id: Id, params: Union[m.WebhookUpdateParams, Body], *, correlation_id: Optional[str] = None) -> m.Webhook:
        with _correlation.use(correlation_id):
            return self._api.update_webhook(
                webhook_id=_id("webhook_id", webhook_id),
                webhook_update_params=_body(m.WebhookUpdateParams, params))

    def delete(self, webhook_id: Id, *, correlation_id: Optional[str] = None) -> None:
        with _correlation.use(correlation_id):
            self._api.delete_webhook(webhook_id=_id("webhook_id", webhook_id))


class BinLookup(_Resource):
    """BIN lookup: ``client.bin_lookup``."""

    _api: BinLookupApi

    def lookup(self, bin: str, *, correlation_id: Optional[str] = None) -> m.BinLookup:
        with _correlation.use(correlation_id):
            return self._api.lookup_bin(bin=_text("bin", bin))


class BankLinks(_Resource):
    """Bank links (Banking API): ``client.bank_links``. Bank link ids are strings."""

    _api: BankLinksApi

    def create(self, params: Union[bm.BankLinkCreateParams, Body], *,
               idempotency_key: Optional[str] = None, correlation_id: Optional[str] = None) -> bm.BankLink:
        with _correlation.use(correlation_id):
            return self._api.create_bank_link(
                bank_link_create_params=_body(bm.BankLinkCreateParams, params),
                _headers=_key(idempotency_key))

    def get(self, bank_link_id: str, *, correlation_id: Optional[str] = None) -> bm.BankLink:
        with _correlation.use(correlation_id):
            return self._api.get_bank_link(bank_link_id=_text("bank_link_id", bank_link_id))

    def list(self, *, subaccount_id: Optional[Id] = None, state: Optional[str] = None,
             limit: Optional[int] = None, cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[bm.BankLink]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_bank_links(
                subaccount_id=_uuid("subaccount_id", subaccount_id), state=state, limit=limit,
                cursor=cursor))

    def list_all(self, *, subaccount_id: Optional[Id] = None, state: Optional[str] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[bm.BankLink]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, 
            subaccount_id=subaccount_id, state=state, limit=limit, cursor=cursor))

    def update(self, bank_link_id: str, params: Union[bm.BankLinkUpdateParams, Body], *, correlation_id: Optional[str] = None) -> bm.BankLink:
        with _correlation.use(correlation_id):
            return self._api.update_bank_link(
                bank_link_id=_text("bank_link_id", bank_link_id),
                bank_link_update_params=_body(bm.BankLinkUpdateParams, params))

    def delete(self, bank_link_id: str, *, correlation_id: Optional[str] = None) -> None:
        with _correlation.use(correlation_id):
            self._api.delete_bank_link(bank_link_id=_text("bank_link_id", bank_link_id))

    def sync(self, bank_link_id: str, params: Union[bm.BankLinkSyncParams, Body, None] = None, *, correlation_id: Optional[str] = None) -> bm.BankLinkSyncResult:
        with _correlation.use(correlation_id):
            body = None if params is None else _body(bm.BankLinkSyncParams, params)
            return self._api.sync_bank_link(
                bank_link_id=_text("bank_link_id", bank_link_id),
                bank_link_sync_params=body)


class BankAccounts(_Resource):
    """Bank accounts (Banking API): ``client.bank_accounts``. ``update`` takes
    ``BankAccountCardsUpdate`` or ``BankAccountDisconnect`` (or a dict), not the oneOf wrapper."""

    _api: BankAccountsApi

    def get(self, bank_account_id: Id, *, correlation_id: Optional[str] = None) -> bm.BankAccount:
        with _correlation.use(correlation_id):
            return self._api.get_bank_account(
                bank_account_id=_id("bank_account_id", bank_account_id))

    def list(self, *, subaccount_id: Optional[Id] = None, state: Optional[str] = None,
             card_id: Optional[Id] = None, limit: Optional[int] = None,
             cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[bm.BankAccount]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_bank_accounts(
                subaccount_id=_uuid("subaccount_id", subaccount_id), state=state,
                card_id=_uuid("card_id", card_id), limit=limit, cursor=cursor))

    def list_all(self, *, subaccount_id: Optional[Id] = None, state: Optional[str] = None,
                 card_id: Optional[Id] = None, limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[bm.BankAccount]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, 
            subaccount_id=subaccount_id, state=state, card_id=card_id, limit=limit, cursor=cursor))

    def update(self, bank_account_id: Id,
               params: Union[bm.BankAccountCardsUpdate, bm.BankAccountDisconnect,
                             bm.BankAccountUpdateParams, Body], *, correlation_id: Optional[str] = None) -> bm.BankAccountUpdateResult:
        with _correlation.use(correlation_id):
            variants = (bm.BankAccountCardsUpdate, bm.BankAccountDisconnect)
            if isinstance(params, Mapping):
                _needs_a_variant("UpdateBankAccount", params, variants)
            body = _one_of(bm.BankAccountUpdateParams, params, variants)
            return self._api.update_bank_account(
                bank_account_id=_id("bank_account_id", bank_account_id),
                bank_account_update_params=body)

    def delete(self, bank_account_id: Id, *, correlation_id: Optional[str] = None) -> None:
        with _correlation.use(correlation_id):
            self._api.delete_bank_account(bank_account_id=_id("bank_account_id", bank_account_id))

    def backfill(self, bank_account_id: Id, params: Union[bm.BankAccountBackfillParams, Body], *, correlation_id: Optional[str] = None) -> bm.BankAccountBackfillResult:
        with _correlation.use(correlation_id):
            return self._api.backfill_bank_account(
                bank_account_id=_id("bank_account_id", bank_account_id),
                bank_account_backfill_params=_body(bm.BankAccountBackfillParams, params))

    def refresh(self, bank_account_id: Id, *, correlation_id: Optional[str] = None) -> bm.BankAccountRefreshResult:
        with _correlation.use(correlation_id):
            return self._api.refresh_bank_account(
                bank_account_id=_id("bank_account_id", bank_account_id))

    def refresh_transactions(self, bank_account_id: Id, *, correlation_id: Optional[str] = None) -> bm.BankAccountTransactionsRefreshResult:
        with _correlation.use(correlation_id):
            return self._api.refresh_bank_account_transactions(
                bank_account_id=_id("bank_account_id", bank_account_id))

    def link_enrolled_cards(self, params: Union[bm.BankAccountLinkCardsParams, Body], *, correlation_id: Optional[str] = None) -> bm.BankAccountLinkCardsResult:
        with _correlation.use(correlation_id):
            return self._api.link_enrolled_cards(
                bank_account_link_cards_params=_body(bm.BankAccountLinkCardsParams, params))

    def run_maintenance(self, params: Union[bm.BankAccountMaintenanceParams, Body], *, correlation_id: Optional[str] = None) -> bm.BankAccountMaintenanceResult:
        with _correlation.use(correlation_id):
            return self._api.run_bank_account_maintenance(
                bank_account_maintenance_params=_body(bm.BankAccountMaintenanceParams, params))


class BankSubscriptions(_Resource):
    """Bank subscriptions (Banking API): ``client.bank_subscriptions``."""

    _api: BankSubscriptionsApi

    def get(self, bank_subscription_id: Id, *, correlation_id: Optional[str] = None) -> bm.BankSubscription:
        with _correlation.use(correlation_id):
            return self._api.get_bank_subscription(
                bank_subscription_id=_id("bank_subscription_id", bank_subscription_id))

    def get_by_connection(self, connection_id: str, *, correlation_id: Optional[str] = None) -> bm.BankSubscription:
        with _correlation.use(correlation_id):
            return self._api.get_bank_subscription_by_connection(
                connection_id=_text("connection_id", connection_id))

    def list(self, *, subaccount_id: Optional[Id] = None, state: Optional[str] = None,
             connection_id: Optional[str] = None, limit: Optional[int] = None,
             cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[bm.BankSubscription]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_bank_subscriptions(
                subaccount_id=_uuid("subaccount_id", subaccount_id), state=state,
                connection_id=connection_id, limit=limit, cursor=cursor))

    def list_all(self, *, subaccount_id: Optional[Id] = None, state: Optional[str] = None,
                 connection_id: Optional[str] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[bm.BankSubscription]:
        return _every(lambda cursor: self.list(correlation_id=correlation_id, 
            subaccount_id=subaccount_id, state=state, connection_id=connection_id, limit=limit,
            cursor=cursor))


class BankTransactions(_Resource):
    """Bank transactions (Banking API): ``client.bank_transactions``. Every call is per subaccount."""

    _api: BankTransactionsApi

    def get(self, subaccount_id: Id, transaction_id: Id, *, correlation_id: Optional[str] = None) -> bm.BankTransaction:
        with _correlation.use(correlation_id):
            return self._api.get_bank_transaction(
                subaccount_id=_id("subaccount_id", subaccount_id),
                transaction_id=_id("transaction_id", transaction_id))

    def list(self, subaccount_id: Id, *, bank_account_id: Optional[Id] = None,
             card_id: Optional[Id] = None, start_date: Optional[date] = None,
             end_date: Optional[date] = None, min_amount: Optional[float] = None,
             max_amount: Optional[float] = None, transaction_type: Optional[str] = None,
             matched: Optional[str] = None, source: Optional[str] = None,
             limit: Optional[int] = None, cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[bm.BankTransaction]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_bank_transactions(
                subaccount_id=_id("subaccount_id", subaccount_id),
                bank_account_id=_uuid("bank_account_id", bank_account_id),
                card_id=_uuid("card_id", card_id), start_date=start_date, end_date=end_date,
                min_amount=min_amount, max_amount=max_amount, transaction_type=transaction_type,
                matched=matched, source=source, limit=limit, cursor=cursor))

    def list_all(self, subaccount_id: Id, *, bank_account_id: Optional[Id] = None,
                 card_id: Optional[Id] = None, start_date: Optional[date] = None,
                 end_date: Optional[date] = None, min_amount: Optional[float] = None,
                 max_amount: Optional[float] = None, transaction_type: Optional[str] = None,
                 matched: Optional[str] = None, source: Optional[str] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[bm.BankTransaction]:
        return _every(lambda cursor: self.list(
            subaccount_id, correlation_id=correlation_id, bank_account_id=bank_account_id, card_id=card_id,
            start_date=start_date, end_date=end_date, min_amount=min_amount,
            max_amount=max_amount, transaction_type=transaction_type, matched=matched,
            source=source, limit=limit, cursor=cursor))

    def trigger_webhooks(self, subaccount_id: Id,
                         params: Union[bm.BankTransactionWebhooksParams, Body], *, correlation_id: Optional[str] = None) -> bm.BankTransactionWebhooksResult:
        with _correlation.use(correlation_id):
            return self._api.trigger_bank_transaction_webhooks(
                subaccount_id=_id("subaccount_id", subaccount_id),
                bank_transaction_webhooks_params=_body(bm.BankTransactionWebhooksParams, params))


class TransactionMatches(_Resource):
    """Matches between bank and card transactions (Banking API): ``client.transaction_matches``."""

    _api: TransactionMatchesApi

    def get(self, subaccount_id: Id, transaction_match_id: Id, *, correlation_id: Optional[str] = None) -> bm.TransactionMatch:
        with _correlation.use(correlation_id):
            return self._api.get_transaction_match(
                subaccount_id=_id("subaccount_id", subaccount_id),
                transaction_match_id=_id("transaction_match_id", transaction_match_id))

    def list(self, subaccount_id: Id, *, bank_account_id: Optional[Id] = None,
             card_id: Optional[Id] = None, bank_transaction_id: Optional[Id] = None,
             card_transaction_id: Optional[Id] = None, min_confidence: Optional[str] = None,
             start_date: Optional[date] = None, end_date: Optional[date] = None,
             limit: Optional[int] = None, cursor: Optional[str] = None, correlation_id: Optional[str] = None) -> Page[bm.TransactionMatch]:
        with _correlation.use(correlation_id):
            return _page(self._api.list_transaction_matches(
                subaccount_id=_id("subaccount_id", subaccount_id),
                bank_account_id=_uuid("bank_account_id", bank_account_id),
                card_id=_uuid("card_id", card_id),
                bank_transaction_id=_uuid("bank_transaction_id", bank_transaction_id),
                card_transaction_id=_uuid("card_transaction_id", card_transaction_id),
                min_confidence=min_confidence,
                start_date=start_date,
                end_date=end_date,
                limit=limit,
                cursor=cursor))

    def list_all(self, subaccount_id: Id, *, bank_account_id: Optional[Id] = None,
                 card_id: Optional[Id] = None, bank_transaction_id: Optional[Id] = None,
                 card_transaction_id: Optional[Id] = None, min_confidence: Optional[str] = None,
                 start_date: Optional[date] = None, end_date: Optional[date] = None,
                 limit: Optional[int] = None, correlation_id: Optional[str] = None) -> Iterator[bm.TransactionMatch]:
        return _every(lambda cursor: self.list(
            subaccount_id, correlation_id=correlation_id, bank_account_id=bank_account_id, card_id=card_id,
            bank_transaction_id=bank_transaction_id, card_transaction_id=card_transaction_id,
            min_confidence=min_confidence, start_date=start_date, end_date=end_date, limit=limit,
            cursor=cursor))


NAMESPACES: Dict[str, Tuple[type, type]] = {
    "bin_lookup": (BinLookup, BinLookupApi),
    "cards": (Cards, CardApi),
    "card_subscriptions": (CardSubscriptions, CardSubscriptionApi),
    "card_verifications": (CardVerifications, CardVerificationApi),
    "enrollment_links": (EnrollmentLinks, EnrollmentLinksApi),
    "enrollment_methods": (EnrollmentMethods, EnrollmentMethodsApi),
    "network_bulk_enrollments": (NetworkBulkEnrollments, NetworkBulkEnrollmentsApi),
    "network_bulk_feeds": (NetworkBulkFeeds, NetworkBulkFeedsApi),
    "subaccounts": (Subaccounts, SubaccountsApi),
    "transaction_messages": (TransactionMessages, TransactionMessagesApi),
    "transactions": (Transactions, TransactionsApi),
    "webhooks": (Webhooks, WebhooksApi),
}
"""The card API namespaces: attribute name, namespace class and the generated class under it."""

BANKING_NAMESPACES: Dict[str, Tuple[type, type]] = {
    "bank_accounts": (BankAccounts, BankAccountsApi),
    "bank_links": (BankLinks, BankLinksApi),
    "bank_subscriptions": (BankSubscriptions, BankSubscriptionsApi),
    "bank_transactions": (BankTransactions, BankTransactionsApi),
    "transaction_matches": (TransactionMatches, TransactionMatchesApi),
}
"""The Banking API namespaces, on the client itself (``client.bank_links``)."""
