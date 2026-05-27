class InvalidInput(Exception):
    def __init__(self, message: str = "Invalid input") -> None:
        self.message = message
        super().__init__(message)
