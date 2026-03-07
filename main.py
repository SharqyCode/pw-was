from httpparser import HTTPParser
from simpleconfiglexer import SimpleConfigLexer, visualize_token_stream
from simpleconfigparser import SimpleConfigParser

def main():
    # 
    # 
    # 
    # http_parser = HTTPParser()
    # message = b"POST /index.html HTTP/1.1\r\nauthentication: Bearer abcd1234\r\ncontent-length:8\r\n\r\nname=Ali"
    # stream = message.encode("iso-8859-1", errors="strict")
    # print(http_parser.parse(message))

    config_text = '''
        server {
        listen 8080;
        location / {
            root /var/www;
        }
        }
        '''

    lexer = SimpleConfigLexer(config_text)
    parser = SimpleConfigParser(lexer.tokens)
    print(parser.parse())

if __name__ == "__main__":
    main()