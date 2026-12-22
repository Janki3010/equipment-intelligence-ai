class StopEvaluator:

    MAX_SEARCHES = 3

    def should_stop(self, state) -> bool:
        if state.status == "completed":
            return True

        if state.search_count >= self.MAX_SEARCHES:
            return True

        if not state.needs_search:
            return True

        return False