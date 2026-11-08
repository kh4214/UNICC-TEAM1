"""Small, testable Streamlit session-state helpers for manual collection."""


PENDING_RESPONSE_CLEAR = "_pending_response_clear"


def response_widget_key(collection_id, task_id):
    """Keep typed text scoped to one collection/task combination."""
    return f"manual_response::{collection_id}::{task_id}"


def schedule_response_clear(state, key):
    """Defer clearing until the next rerun, before the widget is created."""
    state[PENDING_RESPONSE_CLEAR] = key


def apply_pending_response_clear(state):
    """Clear only a successfully saved response; preserve all other settings."""
    key = state.pop(PENDING_RESPONSE_CLEAR, None)
    if key is not None:
        state[key] = ""
    return key
