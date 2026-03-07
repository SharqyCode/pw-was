import re

Token = tuple[str, str]

class SimpleConfigLexer():

    TOKEN_PATTERNS = [
        ("COMMENT", r"#.*"),
        ("LBRACE", r"\{"),
        ("RBRACE", r"\}"),
        ("SEMICOLON", r";"),
        ("STRING", r'"[^"]*"'),
        ("WORD", r"[a-zA-Z0-9_./\-]+"),
        ("WHITESPACE", r"[ \t\r\n]+"),
    ]

    def __init__(self, config_text: str):
        self.config_text = config_text
        self.tokens = self.tokenize()

    def tokenize(self) -> list[Token]:
        pattern = "|".join(f"(?P<{name}>{regex})" for name, regex in self.TOKEN_PATTERNS)
        token_re = re.compile(pattern)

        pos = 0
        tokens: list[Token] = []
        while pos < len(self.config_text):
            match = token_re.match(self.config_text, pos)

            if not match:
                raise SyntaxError(f"Unexpected character at position {pos}: {self.config_text[pos]!r}")

            kind = match.lastgroup
            value = match.group()

            if kind in ("WHITESPACE", "COMMENT"):
                pass
            elif kind == "STRING":
                tokens.append((kind, value.strip('"')))
            else:
                tokens.append((kind, value))
            
            pos = match.end()
        
        return tokens



def visualize_token_stream(tokens: list[Token]) -> None:
    indent = 0
    for token_type, value in tokens:
        if token_type == "RBRACE":
            indent -= 1
        print("  " * indent + f"{token_type:10}: {value}")
        if token_type == "LBRACE":
            indent += 1