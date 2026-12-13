from collections.abc import Callable
from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str):
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        return self._run(
            lambda storage, login, session: storage.withdraw(login, session, amount),
            accepts_incorrect_session=True,
            accepts_no_money=True,
        )

    def deposit(self, amount: float) -> OperationResponse:
        return self._run(
            lambda storage, login, session: storage.deposit(login, session, amount)
        )

    def get_balance(self) -> OperationResponse:
        return self._run(
            lambda storage, login, session: storage.get_balance(login, session),
            accepts_incorrect_session=True,
        )

    def _run(
        self,
        operation: Callable[[IAccountDataSource, str, int], OperationResponse],
        *,
        accepts_incorrect_session: bool = False,
        accepts_no_money: bool = False,
    ) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = operation(self.storage, self.login, self.active_session)
        return self._normalize_response(
            response, accepts_incorrect_session, accepts_no_money
        )

    @staticmethod
    def _normalize_response(
        response: OperationResponse,
        accepts_incorrect_session: bool,
        accepts_no_money: bool,
    ) -> OperationResponse:
        response_type = OperationResponse
        code = response.code
        common = {
            response_type.CONNECTION_ERROR: response_type.CONNECTION_ERROR_RESPONSE,
            response_type.NOT_LOGGED: response_type.NOT_LOGGED_RESPONSE,
            response_type.UNDEFINED_ERROR: response,
        }
        if accepts_incorrect_session:
            common[response_type.INCORRECT_SESSION] = (
                response_type.INCORRECT_SESSION_RESPONSE
            )
        if code in common:
            return common[code]

        balance_codes = {response_type.SUCCEED}
        if accepts_no_money:
            balance_codes.add(response_type.NO_MONEY)
        if code in balance_codes and isinstance(response.body, float):
            return response_type(code, response.body)
        return response_type(response_type.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
