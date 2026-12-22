class MemoryService:
    def __init__(self):
        self.max_messages_before_summary = 20

    async def generate_summary(
        self,
        llm,
        existing_summary: str,
        messages: list,
    ) -> str:

        conversation_text = "\n".join(
            f'{message["role"]}: {message["content"]}'
            for message in messages
        )

        system_prompt = """
        You are a conversation memory summarizer.

        Create a concise summary of the conversation.

        Preserve:
        1. frontend_pages names and types.
        2. Problems discussed.
        3. Diagnoses and troubleshooting steps.
        4. Maintenance recommendations.
        5. Important user preferences.
        6. Unresolved questions.

        Do not invent information.
        Do not include unnecessary greetings.
        """

        user_prompt = f"""
        Existing memory:

        {existing_summary}

        Conversation messages:

        {conversation_text}

        Create an updated conversation memory.
        """

        return await llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
        )