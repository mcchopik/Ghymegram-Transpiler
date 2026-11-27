import argparse
import re
import urllib.request

DEFAULT_URL = "https://raw.githubusercontent.com/TelegramMessenger/Telegram-iOS/master/submodules/TelegramUI/Components/Chat/ChatMessageItemCommon/Sources/ChatMessageBubblelessMetrics.swift"
DEFAULT_OUT = "TMessagesProj/src/main/java/com/exteragram/messenger/ios/IosMetrics.kt"

EXTRA = [
    ("CHAT_TEXT_INPUT_MIN_FONT_SIZE", "17.0"),
    ("CHAT_TEXT_INPUT_TOP_INSET", "4.5"),
    ("CHAT_TEXT_INPUT_BOTTOM_INSET", "5.5"),
]

CONST = re.compile(r"public let\s+(\w+)\s*:\s*CGFloat\s*=\s*([0-9]+(?:\.[0-9]+)?)")
FUNC = re.compile(r"public func\s+(\w+)\([^\n]*\)\s*->\s*CGFloat\s*\{(.*?)\n\}", re.S)
RETURN = re.compile(r"return\s+([0-9]+(?:\.[0-9]+)?)")


def camel_to_upper(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).upper()


def convert(sources, package):
    pairs = list(EXTRA)
    for source in sources:
        pairs += [(camel_to_upper(k), v) for k, v in CONST.findall(source)]
        for name, body in FUNC.findall(source):
            match = RETURN.search(body)
            if match:
                pairs.append((camel_to_upper(name), match.group(1)))
    seen = set()
    unique = []
    for key, value in pairs:
        if key not in seen:
            seen.add(key)
            unique.append((key, value))
    lines = ["package %s" % package, "", "object IosMetrics {"]
    lines += ["    const val %s = %sf" % (k, v) for k, v in unique]
    lines += ["}", ""]
    return "\n".join(lines), len(unique)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--file", action="append")
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--package", default="com.exteragram.messenger.ios")
    args = parser.parse_args()
    sources = []
    if args.file:
        for path in args.file:
            with open(path, encoding="utf-8") as handle:
                sources.append(handle.read())
    else:
        with urllib.request.urlopen(args.url, timeout=30) as response:
            sources.append(response.read().decode("utf-8"))
    kotlin, count = convert(sources, args.package)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(kotlin)
    print("generated %s constants into %s" % (count, args.out))


if __name__ == "__main__":
    main()
