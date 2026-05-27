class NotFound(Exception):
    def __init__(self, message: str = "Not found") -> None:
        self.message = message
        super().__init__(message)
