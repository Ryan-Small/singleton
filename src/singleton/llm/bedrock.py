"""AWS Bedrock LLM client implementation."""

import asyncio
import time
from functools import partial
from typing import Any

import boto3
import structlog


class BedrockClient:
    """LLM client using AWS Bedrock as the backend."""

    def __init__(self, region: str, model_id: str) -> None:
        """Initialize BedrockClient.

        Args:
            region: AWS region for Bedrock (e.g., us-east-1).
            model_id: The Bedrock model ID to use.
        """
        self.region = region
        self.model_id = model_id
        self.client = boto3.client("bedrock-runtime", region_name=region)
        self.logger = structlog.get_logger()

    async def generate(self, prompt: str, system: str | None = None) -> str:
        """Generate a response using AWS Bedrock.

        Args:
            prompt: The input text to send to the LLM.
            system: Optional system prompt to set context.

        Returns:
            The generated response text.

        Raises:
            Exception: If the Bedrock API call fails.
        """
        self.logger.info("llm_request_started", provider="bedrock", model=self.model_id)
        start = time.monotonic()

        try:
            # Build messages for converse API
            messages: list[dict[str, Any]] = [
                {"role": "user", "content": [{"text": prompt}]}
            ]

            # Build request kwargs
            kwargs: dict[str, Any] = {
                "modelId": self.model_id,
                "messages": messages,
            }

            # Add system prompt if provided
            if system:
                kwargs["system"] = [{"text": system}]

            # Run sync boto3 call in executor for async compatibility
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, partial(self.client.converse, **kwargs)
            )

            duration = time.monotonic() - start

            # Extract response text
            output = response.get("output", {})
            message = output.get("message", {})
            content = message.get("content", [])
            response_text = content[0].get("text", "") if content else ""

            self.logger.info(
                "llm_request_completed",
                provider="bedrock",
                model=self.model_id,
                duration_seconds=round(duration, 2),
            )

            return response_text

        except Exception as e:
            self.logger.error(
                "llm_request_failed",
                provider="bedrock",
                error=str(e),
            )
            raise
