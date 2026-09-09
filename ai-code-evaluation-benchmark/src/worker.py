"""Execute one trusted sample. Process separation is NOT a security sandbox."""
import json
import sys


def main():
    request = json.load(sys.stdin)
    namespace = {'__name__': '__candidate__'}
    try:
        exec(compile(request['code'], '<candidate>', 'exec'), namespace)
        value = namespace['solve'](request['input'])
        outcome = {'kind': 'value', 'value': value}
    except Exception as exc:
        outcome = {'kind': 'exception', 'exception': type(exc).__name__}
    try:
        payload = json.dumps(outcome, allow_nan=False)
    except (TypeError, ValueError):
        payload = json.dumps({'kind': 'protocol_error', 'detail': 'Result is not finite JSON'})
    print(payload)


if __name__ == '__main__':
    main()
