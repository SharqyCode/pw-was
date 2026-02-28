# Request format
# METHOD URL VERSION
# h1: val1
# h2: val2
# 
# body

# Example 1
# GET /index.html HTTP/1.1
# Host: www.example.com
# User-Agent: Mozilla/5.0
# Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8
# Accept-Language: en-US,en;q=0.5
# Connection: keep-alive

# Example 2 
# POST /submit_form HTTP/1.1
# Host: www.example.com
# Content-Type: application/x-www-form-urlencoded
# Content-Length: 32

# name=FirstName+LastName&email=test@example.com
class IncompleteMessageError(Exception):
    """
    Raised when parser determines that the data buffer does not 
    yet contain a complete HTTP message. Signals to the server: 
    "The input is valid so far but you need to add more bytes before retrying parsing." 
    """
    pass

class InvalidMessageError(Exception):
    """
    Raised when the parser finds a structural or syntactic problem in the
    data buffer that cannot be fixed by reading more bytes. Signals to the
    server: “this request is malformed—respond with an error (e.g. 400 Bad Request).”
    """
    pass

class HTTPMessage:

    def __init__(self, method: str, url: str, version: str, headers: dict[str, str], body: bytes):
        self.method = method
        self.url = url
        self.version = version
        self.headers = headers
        self.body = body

    def __repr__(self):
        snippet = self.body[:100]
        return (
            f"HTTPMessage(method={self.method!r}, url={self.url!r}), \n"
            f"version{self.version}, headers={self.headers}, \n"
            f"body={snippet!r}{"..." if len(snippet) > 0 else ""}"
        )


class HTTPParser:

   @staticmethod
   def parse(data: bytes) -> tuple[HTTPMessage | None , int]:
    
    if not data:
        return none, 0
    
    # Ensure request is correctly formatted
    sep = b"\r\n\r\n"
    idx = data.find(sep)
    if idx == -1:
        raise InvalidMessageError("Incomplete headers: missing CRLF CRLF separator.")
    
    # Split header from potential body
    headerText = data[:idx].decode("iso-8859-1", errors="replace")
    rest = data[idx + len(sep):]

    # Split header into lines
    lines = headerText.split("\r\n")
    start_line = lines[0]
    header_lines = lines[1:]

    # Parse start line into Method, URL/Status, Version
    parts = start_line.split(" ",2)
    if len(parts) != 3:
        raise InvalidMessageError(f"Malformed start line: {start_line!r}")
    method, url, version = parts

    # Parse header into Dict
    headers: dict[str, str] = {}
    for line in header_lines:
        if not line:
            continue
        if ':' not in line:
            raise InvalidMessageError("Bad header line: {line!r}")
        name, value = line.split(":", 1)
        headers[name.lower().strip()] = value.strip()
    
    # Validate body length via 'content-length' header
    try:
        length_header = headers["content-length"]
    except KeyError:
        length_header = None
    if length_header is not None:
        try:
            length = int(length_header)
        except ValueError:
            raise InvalidMessageError(f"Invalid Content-Length value: {length_hdr!r}")
        if length > len(rest):
            raise IncompleteMessageError(f"Body incomplete: expected {length} bytes, got {len(rest)}.")
        
        body = rest[:length]
        consumed = idx + len(sep) + length
    else:
        # No content length (e.g. Method is GET/HEAD)
        body = b""
        consumed = idx + len(sep)

    message = HTTPMessage(method, url, version, headers, body)
    return message, consumed

