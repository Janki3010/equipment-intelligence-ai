class ContextManager:

    def __init__(self):
        self.max_recent_messages = 10
        self.max_history_chars = 12000
        self.max_summary_chars = 4000

    def build_context(
        self,
        conversation,
        recent_messages: list,
    ) -> str:

        summary = conversation.summary or ""

        # Remove the latest message because ChatService
        # adds the current question separately.
        previous_messages = recent_messages[:-1]

        history_parts = []
        total_chars = 0

        # Include the newest messages first.
        for message in reversed(previous_messages):

            content = (
                f'{message["role"]}: {message["content"]}'
            )

            if total_chars + len(content) > self.max_history_chars:
                break

            history_parts.append(content)
            total_chars += len(content)

        history_parts.reverse()

        recent_history = "\n".join(history_parts)

        return f"""
        Long-term conversation memory:

        {summary[:self.max_summary_chars]}

        Recent conversation:

        {recent_history}
        """