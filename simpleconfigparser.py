from typing import Union
from simpleconfiglexer import Token

ConfigDict = dict[str, Union[str , "ConfigDict" , list]]

class SimpleConfigParser:
    """
    Parses a list of tokens into a nested configuration dictionary.

    This parser assumes a simplified NGINX-style format where:
    - Each line is either a directive (ends with ';') or a block (enclosed in { ... }).
    - Blocks can be nested.
    - Blocks may take one argument (e.g. 'location / { ... }').
    """

    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0  # keeps track of which token we're currently parsing

    def parse(self) -> ConfigDict:
        """
        Entry point: parse the full list of tokens and return a nested dictionary.
        This handles the top-level of the configuration (e.g., the main context).
        """
        return self._parse_block()

    def _parse_block(self) -> ConfigDict:
        """
        Parses a block of configuration. This is a recursive function:
        - Called when entering a new { ... } block.
        - Returns a dictionary representing the contents of that block.
        """
        config: ConfigDict = {}

        while self.pos < len(self.tokens):
            token_type, token_value = self.tokens[self.pos]

            # If we reach a closing brace, it means the current block is finished.
            if token_type == "RBRACE":
                self.pos += 1  # consume the '}'
                return config

            # Each line must start with a directive or block name (a WORD).
            if token_type != "WORD":
                raise SyntaxError(f"Expected directive name (WORD), but got {token_type} '{token_value}'")

            # Save the directive or block name.
            key = token_value
            self.pos += 1  # move to the next token

            args = []  # used to collect parameters like '8080' or '/'

            # Now we gather the rest of the tokens for this line,
            # which will be either:
            # - a list of arguments followed by a SEMICOLON (simple directive),
            # - or a list of arguments followed by LBRACE (start of a nested block).
            while self.pos < len(self.tokens):
                t_type, t_value = self.tokens[self.pos]

                if t_type == "LBRACE":
                    # We’ve found a new block. This is something like:
                    # location / { ... }
                    if len(args) > 1:
                        raise SyntaxError(f"Block '{key}' can only have one argument. Found: {args}")

                    self.pos += 1  # consume the '{'
                    block = self._parse_block()  # recursively parse what's inside

                    if args:
                        # Example: location / { ... }
                        # We treat 'location' as the key and '/' as a subkey.
                        arg_key = args[0]
                        if key not in config:
                            config[key] = {}
                        if not isinstance(config[key], dict):
                            raise SyntaxError(f"Cannot nest block under non-dictionary directive '{key}'")
                        config[key][arg_key] = block
                    else:
                        # Example: server { ... }
                        # If there are multiple server blocks, store them as a list.
                        if key in config:
                            if isinstance(config[key], list):
                                config[key].append(block)
                            else:
                                config[key] = [config[key], block]
                        else:
                            config[key] = block
                    break  # done processing this block directive

                elif t_type == "SEMICOLON":
                    # We've reached the end of a simple directive like:
                    # listen 8080;
                    self.pos += 1  # consume the ';'
                    value = args[0] if len(args) == 1 else args

                    # If the same directive appears multiple times, store values in a list.
                    if key in config:
                        if isinstance(config[key], list):
                            config[key].append(value)
                        else:
                            config[key] = [config[key], value]
                    else:
                        config[key] = value
                    break  # done processing this simple directive

                elif t_type != "WORD":
                    # We only expect WORDs as arguments before we hit '{' or ';'
                    raise SyntaxError(f"Unexpected token in argument list: {t_type} '{t_value}'")

                else:
                    # This is an argument — e.g., the '8080' in `listen 8080;`
                    args.append(t_value)
                    self.pos += 1

            # If we exited the loop without encountering RBRACE (in a block) or SEMICOLON (in root), that's invalid.
            else:
                raise SyntaxError(f"Unexpected end of input after key '{key}' — expected ';' or '{{'.")
        # If we reached the end of the token stream (top-level block), return what we've built so far.
        return config