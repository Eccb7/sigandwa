"""
The optional local language model, run on the CPU by llama.cpp.

Install it with:
    pip install -r requirements-llm.txt
    python -m app.llm.model
"""

import importlib.util
import threading
from typing import Dict, List

from app.llm.config import LLMConfig


class LocalModel:
    def __init__(self, config: LLMConfig):
        self.config = config
        self._llama = None
        self._lock = threading.Lock()  # llama.cpp answers one request at a time

    @property
    def available(self) -> bool:
        """True if the package is installed and the model file is in place."""
        return importlib.util.find_spec("llama_cpp") is not None and self.config.file.exists()

    def chat(self, messages: List[Dict[str, str]]) -> str:
        with self._lock:
            if self._llama is None:
                from llama_cpp import Llama

                self._llama = Llama(
                    model_path=str(self.config.file), n_ctx=self.config.context_window, verbose=False
                )
            # The chat format comes from the model file itself.
            reply = self._llama.create_chat_completion(
                messages, max_tokens=self.config.max_tokens, temperature=self.config.temperature
            )
        return reply["choices"][0]["message"]["content"].strip()


def download(config: LLMConfig) -> None:
    from huggingface_hub import hf_hub_download

    print(f"Downloading {config.model_file} from huggingface.co/{config.model_repo}")
    hf_hub_download(config.model_repo, config.model_file, local_dir=str(config.model_path))
    print(f"✓ Saved to {config.file}")


if __name__ == "__main__":
    download(LLMConfig())
