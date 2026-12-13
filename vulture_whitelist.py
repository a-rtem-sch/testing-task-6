"""Public interface whose consumers are outside the analyzed source tree."""

from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.ApiClient import ApiClient

IAuthorizationSource.ping
ApiClient.ping
