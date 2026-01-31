import webbrowser
from typing import Optional, List

from src.domain.enums.register_method import RegisterMethod
from src.infrastructure.configuration_service import ConfigurationService
from src.presentation.components import QProcessWorker


class GUIController:
    """Minimal GUI controller: only Forgot Password flow."""

    def __init__(self):
        self.process = None
        self.configuration_service = ConfigurationService()
        self._process_callbacks = {}

    def _cleanup_process_callback(self, process):
        self._process_callbacks.pop(process, None)

    @staticmethod
    def handle_contact_support():
        webbrowser.open('https://t.me/endpointsynergy')

    def handle_forgot_password_action(
        self,
        add_or_update_row: callable,
        get_is_running: callable,
        set_is_running: callable,
        update_count_bar: callable,
        selected_items: Optional[List],
    ):
        self.process = QProcessWorker(
            get_is_running=get_is_running,
            set_is_running=set_is_running,
            update_count_bar=update_count_bar,
            configuration_service=self.configuration_service,
            selected_items=selected_items,
            action=RegisterMethod.FORGOT_PASSWORD_KATANA.value,
        )

        self._process_callbacks[self.process] = add_or_update_row
        self.process.q_process_response_signal.connect(
            lambda data, p=self.process: self.q_process_response_signal(p, data)
        )
        self.process.finished.connect(lambda: self._cleanup_process_callback(self.process))
        self.process.start()

    def q_process_response_signal(self, process, data):
        """Route worker responses back to the callback registered for that process."""
        callback = self._process_callbacks.get(process)
        if callback:
            callback(data)
