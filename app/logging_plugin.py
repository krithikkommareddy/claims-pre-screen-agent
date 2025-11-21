# app/logging_plugin.py

import json
from pathlib import Path
from datetime import datetime
from typing import Optional

from google.adk.agents.invocation_context import InvocationContext
from google.adk.events import Event
from google.adk.plugins.base_plugin import BasePlugin


class JsonFileLoggingPlugin(BasePlugin):
    """
    Simple plugin that logs every Event to a JSONL file on disk.

    One file per invocation_id:
      logs/<app_name>_<invocation_id>.jsonl

    Each line is one Event serialized as JSON.
    """

    def __init__(self, log_dir: str = "logs") -> None:
        # IMPORTANT: BasePlugin needs a name
        super().__init__(name="json_file_logging")
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

    async def on_event_callback(
        self,
        *,
        invocation_context: InvocationContext,
        event: Event,
    ) -> Optional[Event]:
        """
        Called for every Event produced by the Runner before it is streamed
        back to the caller.
        We just append it to a JSONL log file and return None so the
        original event continues unchanged.
        """

        # Get invocation_id & app_name for file naming
        invocation_id = getattr(invocation_context, "invocation_id", "unknown_invocation")
        app_name = getattr(invocation_context, "app_name", "app")

        # One file per invocation
        log_file = self.log_dir / f"{app_name}_{invocation_id}.jsonl"

        try:
            # Event is a pydantic model – use model_dump if available
            if hasattr(event, "model_dump"):
                event_dict = event.model_dump()
            else:
                # Fallback – very minimal
                event_dict = {
                    "author": getattr(event, "author", None),
                    "content": str(getattr(event, "content", None)),
                    "timestamp": getattr(event, "timestamp", None),
                }

            event_dict["_logged_at_utc"] = datetime.utcnow().isoformat()

            with log_file.open("a", encoding="utf-8") as f:
                json.dump(event_dict, f, default=str)
                f.write("\n")

        except Exception as e:
            # Never break the agent because of logging
            print(f"[JsonFileLoggingPlugin] Failed to write log: {e}")

        # Return None to keep the original event unchanged
        return None