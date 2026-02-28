from httpparser import HTTPParser
def main():
    # 
    # 
    # 
    http_parser = HTTPParser()
    message = b"/index.html HTTP/1.1\r\nauthentication: Bearer abcd1234\r\n\r\n"
    # stream = message.encode("iso-8859-1", errors="strict")
    # print(stream)
    # print(message)
    print(http_parser.parse(message))

if __name__ == "__main__":
    main()