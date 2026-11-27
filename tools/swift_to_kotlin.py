import argparse
import re
import sys

KEYWORDS = {"import", "public", "private", "internal", "let", "var", "func", "return", "if", "else", "switch", "case", "default", "enum", "struct", "true", "false", "in"}
OPS = {"+", "-", "*", "/", "=", ">", "<", ">=", "<=", "==", "&&", "||", "!", "?", ":"}
PUNCT = {"(", ")", "{", "}", "[", "]", ",", ".", ";", "_"}


class Tok:
    def __init__(self, kind, value):
        self.kind = kind
        self.value = value

    def __repr__(self):
        return "%s(%s)" % (self.kind, self.value)


def strip_comments(src):
    result = []
    i = 0
    while i < len(src):
        if src[i:i + 3] == '"""':
            j = src.find('"""', i + 3)
            j = len(src) if j < 0 else j + 3
            result.append(src[i:j])
            i = j
            continue
        if src[i] == '"':
            j = i + 1
            while j < len(src):
                if src[j] == "\\":
                    j += 2
                elif src[j] == '"':
                    j += 1
                    break
                else:
                    j += 1
            result.append(src[i:j])
            i = j
            continue
        if src[i:i + 2] == "//":
            j = src.find("\n", i)
            if j < 0:
                break
            result.append("\n")
            i = j + 1
            continue
        if src[i:i + 2] == "/*":
            depth = 1
            i += 2
            while i < len(src) and depth:
                if src[i:i + 2] == "/*":
                    depth += 1
                    i += 2
                elif src[i:i + 2] == "*/":
                    depth -= 1
                    i += 2
                else:
                    i += 1
            continue
        result.append(src[i])
        i += 1
    return "".join(result)


def skip_attribute(src, i):
    i += 1
    while i < len(src) and (src[i].isalnum() or src[i] == "_" or src[i] == "."):
        i += 1
    while i < len(src) and src[i].isspace():
        i += 1
    if i < len(src) and src[i] == "(":
        depth = 1
        i += 1
        while i < len(src) and depth:
            if src[i] == '"':
                j = i + 1
                while j < len(src) and src[j] != '"':
                    j += 2 if src[j] == "\\" else 1
                i = j + 1
                continue
            if src[i] == "(":
                depth += 1
            elif src[i] == ")":
                depth -= 1
            i += 1
    return i


def tokenize(src):
    src = strip_comments(src)
    tokens = []
    i = 0
    while i < len(src):
        c = src[i]
        if c == "@":
            i = skip_attribute(src, i)
            continue
        if c.isspace():
            i += 1
            continue
        if src.startswith('"""', i):
            j = src.find('"""', i + 3)
            j = len(src) if j < 0 else j
            text = src[i + 3:j].strip()
            text = re.sub(r"\\\(", "${", text)
            tokens.append(Tok("str", '"' + text.replace('"', '\\"') + '"'))
            i = j + 3 if j < len(src) else len(src)
            continue
        if c == '"':
            j = i + 1
            pieces = []
            while j < len(src):
                if src[j] == "\\" and j + 1 < len(src):
                    if src[j + 1] == "(":
                        k = j + 2
                        depth = 1
                        while k < len(src) and depth:
                            if src[k] == "(":
                                depth += 1
                            elif src[k] == ")":
                                depth -= 1
                            k += 1
                        pieces.append("${" + src[j + 2:k - 1 if depth == 0 else k] + "}")
                        j = k
                    else:
                        pieces.append(src[j:j + 2])
                        j += 2
                elif src[j] == '"':
                    j += 1
                    break
                else:
                    pieces.append(src[j])
                    j += 1
            tokens.append(Tok("str", '"' + "".join(pieces) + '"'))
            i = j
            continue
        if c == "`":
            j = src.find("`", i + 1)
            tokens.append(Tok("id", src[i + 1:j] if j > i else "`"))
            i = j + 1 if j > i else i + 1
            continue
        if c.isdigit() or (c == "." and i + 1 < len(src) and src[i + 1].isdigit()):
            j = i
            while j < len(src) and (src[j].isdigit() or src[j] == "." or src[j] == "_"):
                j += 1
            tokens.append(Tok("num", src[i:j].replace("_", "")))
            i = j
            continue
        if c.isalpha() or c == "_" or c == "#":
            j = i
            while j < len(src) and (src[j].isalnum() or src[j] == "_"):
                j += 1
            word = src[i:j]
            tokens.append(Tok("kw" if word in KEYWORDS else "id", word))
            i = j
            continue
        if c == "$":
            j = i + 1
            while j < len(src) and src[j].isdigit():
                j += 1
            tokens.append(Tok("id", "$" if j == i + 1 else "$" + src[i + 1:j]))
            i = j
            continue
        for op in ("...", "..<", "??", "&&", "||", ">=", "<=", "=="):
            if src.startswith(op, i):
                tokens.append(Tok("op", op))
                i += len(op)
                break
        else:
            if c in OPS or c in "|&^%~":
                tokens.append(Tok("op", c))
            elif c in PUNCT:
                tokens.append(Tok("p", c))
            else:
                tokens.append(Tok("x", c))
            i += 1
    return tokens


TYPES = {"CGFloat": "Float", "Int": "Int", "Bool": "Boolean", "String": "String", "Double": "Double", "CGRect": "RectF", "UIEdgeInsets": "EdgeInsets"}
CONSTS = {"UIScreenPixel": "0.5f", "CGFloat.greatestFiniteMagnitude": "Float.MAX_VALUE"}
FUNCS = {"max": "kotlin.math.max", "min": "kotlin.math.min", "abs": "kotlin.math.abs", "floor": "kotlin.math.floor", "ceil": "kotlin.math.ceil"}


def lower_first(name):
    return name[0].lower() + name[1:]


def upper_snake(name):
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).upper()


class Parser:
    def __init__(self, tokens):
        self.t = tokens
        self.i = 0
        self.out = []
        self.enums = set()

    def peek(self, n=0):
        return self.t[self.i + n] if self.i + n < len(self.t) else Tok("eof", "")

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def expect(self, value):
        tok = self.take()
        if tok.value != value:
            raise SyntaxError("expected %r got %r" % (value, tok.value))

    def parse(self):
        while self.peek().kind != "eof":
            self.top_decl()
        return "\n".join(self.out), self.enums

    def top_decl(self):
        tok = self.take()
        if tok.value in ("import", "public", "private", "internal"):
            if self.peek().value == "enum":
                self.parse_enum()
            return
        if tok.value == "enum":
            self.parse_enum()
            return
        if tok.value in ("let", "var"):
            self.parse_let(tok.value)
            return
        if tok.value == "func":
            self.parse_func()
            return
        if tok.value == "struct":
            self.skip_block()
            return

    def parse_enum(self):
        self.expect("enum")
        name = self.take().value
        self.skip_to_brace()
        body = self.collect_block()
        cases = [t.value for t in body if t.kind == "id"]
        self.enums.add(name)
        lines = ["enum class %s {" % name]
        lines += ["    %s," % upper_snake(c) for c in cases]
        lines.append("}")
        self.out.append("\n".join(lines))

    def skip_to_brace(self):
        while self.peek().kind != "eof" and self.peek().value != "{":
            self.take()

    def skip_group(self, start, end):
        self.expect(start)
        depth = 1
        while depth and self.peek().kind != "eof":
            tok = self.take()
            if tok.value == start:
                depth += 1
            elif tok.value == end:
                depth -= 1

    def collect_block(self):
        self.expect("{")
        depth = 1
        body = []
        while depth and self.peek().kind != "eof":
            tok = self.take()
            if tok.value == "{":
                depth += 1
            elif tok.value == "}":
                depth -= 1
                if depth == 0:
                    break
            body.append(tok)
        return body

    def skip_block(self):
        self.skip_to_brace()
        self.collect_block()

    def parse_type(self):
        tok = self.take()
        name = tok.value
        if name == "[":
            self.take()
            inner = self.parse_type()
            if self.peek().value == ":":
                self.take()
                value = self.parse_type()
                self.expect("]")
                return "Map<%s, %s>" % (inner, value)
            self.expect("]")
            return "List<%s>" % inner
        if name == "Optional":
            self.expect("<")
            inner = self.parse_type()
            self.expect(">")
            return "%s?" % inner
        base = TYPES.get(name.rstrip("?"), name.rstrip("!"))
        if self.peek().value in ("?", "!"):
            self.take()
            return base + "?"
        return base

    def parse_let(self, kind):
        if self.peek().value in ("let", "var"):
            kind = self.take().value
        name = self.take().value
        if self.peek().value == ":":
            self.take()
            typ = self.parse_type()
            self.expect("=")
            expr = self.expr()
            self.out.append("%s %s: %s = %s" % ("val" if kind == "let" else "var", lower_first(name), typ, expr))
        else:
            self.expect("=")
            expr = self.expr()
            self.out.append("%s %s = %s" % ("val" if kind == "let" else "var", lower_first(name), expr))

    def parse_func(self):
        name = self.take().value
        if self.peek().value == "<":
            self.skip_group("<", ">")
        params = []
        if self.peek().value == "(":
            self.take()
            while self.peek().value != ")":
                pname = self.take().value
                if self.peek().value == ":":
                    self.take()
                    ptype = self.parse_type()
                    params.append((lower_first(pname), ptype))
                else:
                    params.append((lower_first(pname), "Any"))
                if self.peek().value == ",":
                    self.take()
            self.expect(")")
        ret = "Unit"
        if self.peek().value == "->":
            self.take()
            if self.peek().value == "(":
                self.skip_group("(", ")")
                ret = "Any"
            else:
                ret = self.parse_type()
        while self.peek().kind != "eof" and self.peek().value != "{":
            self.take()
        body = self.collect_block() if self.peek().value == "{" else []
        lines = ["fun %s(%s): %s {" % (lower_first(name), ", ".join("%s: %s" % p for p in params), ret)]
        lines += self.stmts(body, 1)
        lines.append("}")
        self.out.append("\n".join(lines))

    def expr(self, min_prec=0):
        left = self.unary()
        precs = {"+": 1, "-": 1, "*": 2, "/": 2, "==": 1, "!=": 1, ">": 1, "<": 1, ">=": 1, "<=": 1, "&&": 0, "||": 0}
        while self.peek().kind == "op" and precs.get(self.peek().value, -1) >= min_prec:
            op = self.take().value
            right = self.expr(precs[op] + 1)
            left = "(%s %s %s)" % (left, "==" if op == "==" else op, right)
        return left

    def unary(self):
        tok = self.take()
        if tok.value == "-":
            return "-%s" % self.unary()
        if tok.value == "(":
            vals = [self.expr()]
            while self.peek().value == ",":
                self.take()
                vals.append(self.expr())
            self.expect(")")
            if len(vals) == 1:
                return vals[0]
            return "Pair(%s)" % ", ".join(vals)
        if tok.kind == "num":
            value = tok.value
            return value + ("f" if "." in value and not value.endswith("f") else "")
        if tok.kind == "str":
            return tok.value
        if tok.value == "true" or tok.value == "false":
            return tok.value
        if tok.kind == "id":
            name = tok.value
            if self.peek().value == "(":
                self.take()
                args = []
                while self.peek().value != ")":
                    args.append(self.expr())
                    if self.peek().value == ",":
                        self.take()
                self.expect(")")
                fn = FUNCS.get(name, lower_first(name))
                return "%s(%s)" % (fn, ", ".join(args))
            if self.peek().value == ".":
                self.take()
                member = self.take().value
                if name in self.enums:
                    return "%s.%s" % (name, upper_snake(member))
                return "%s.%s" % (lower_first(name), lower_first(member))
            return CONSTS.get(name, lower_first(name))
        raise SyntaxError("unexpected token %r" % tok.value)

    def stmts(self, tokens, indent):
        sub = Parser(tokens)
        sub.enums = self.enums
        sub.out = []
        lines = []
        i = 0
        modifiers = {"public", "private", "internal", "fileprivate", "final", "override", "static", "class", "mutating", "nonmutating", "lazy", "weak", "unowned", "required", "convenience", "open"}
        while i < len(tokens):
            tok = tokens[i]
            if tok.value in modifiers:
                i += 1
                continue
            if tok.value in ("let", "var"):
                sub.t = tokens[i:]
                sub.i = 0
                sub.parse_let(tok.value)
                lines.append("    " * indent + sub.out[-1])
                consumed = sub.i
                i += consumed
                continue
            if tok.value == "return":
                sub.t = tokens[i:]
                sub.i = 0
                self.take_dummy = None
                sub.take()
                lines.append("    " * indent + "return " + sub.expr())
                i += sub.i
                continue
            if tok.value == "if":
                sub.t = tokens[i:]
                sub.i = 0
                sub.take()
                cond = sub.expr()
                block = []
                while sub.peek().value != "{":
                    sub.take()
                block = sub.collect_block()
                lines.append("    " * indent + "if (%s) {" % cond)
                lines += sub.stmts(block, indent + 1)
                if sub.peek().value == "else":
                    sub.take()
                    if sub.peek().value == "if":
                        lines.append("    " * indent + "} else if (...) {")
                    else:
                        elseblock = sub.collect_block()
                        lines.append("    " * indent + "} else {")
                        lines += sub.stmts(elseblock, indent + 1)
                lines.append("    " * indent + "}")
                i += sub.i
                continue
            if tok.value == "switch":
                sub.t = tokens[i:]
                sub.i = 0
                sub.take()
                subject = sub.expr()
                while sub.peek().value != "{":
                    sub.take()
                block = sub.collect_block()
                lines.append("    " * indent + "when (%s) {" % subject)
                j = 0
                while j < len(block):
                    if block[j].value == "case":
                        j += 1
                        labels = []
                        while j < len(block) and block[j].value not in (":",):
                            v = block[j].value
                            if v.startswith("."):
                                labels.append(upper_snake(v[1:]))
                            elif v != ",":
                                labels.append(upper_snake(v))
                            j += 1
                        j += 1
                        expr_tokens = []
                        while j < len(block) and block[j].value not in ("case", "default"):
                            expr_tokens.append(block[j])
                            j += 1
                        sub.t = expr_tokens
                        sub.i = 0
                        e = sub.expr() if expr_tokens else "Unit"
                        lines.append("    " * (indent + 1) + "%s -> %s" % (", ".join(labels), e))
                    elif block[j].value == "default":
                        j += 1
                        if j < len(block) and block[j].value == ":":
                            j += 1
                        expr_tokens = block[j:]
                        sub.t = expr_tokens
                        sub.i = 0
                        e = sub.expr() if expr_tokens else "Unit"
                        lines.append("    " * (indent + 1) + "else -> %s" % e)
                        break
                    else:
                        j += 1
                lines.append("    " * indent + "}")
                i += sub.i
                continue
            i += 1
        return lines


def compile_sources(sources, package):
    parser = Parser([])
    for source in sources:
        parser.t = tokenize(source)
        parser.i = 0
        parser.parse()
    enums = [e for e in parser.enums if e not in ("CGFloat", "Int")]
    lines = ["package %s" % package, ""]
    for e in sorted(enums):
        pass
    decls = [d for d in parser.out if not d.startswith("enum class")]
    enum_decls = [d for d in parser.out if d.startswith("enum class")]
    lines += enum_decls
    lines.append("")
    lines.append("object IosMetrics {")
    for decl in decls:
        for line in decl.split("\n"):
            lines.append("    " + line)
    lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", action="append", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--package", default="com.exteragram.messenger.ios")
    args = ap.parse_args()
    sources = []
    for path in args.input:
        with open(path, encoding="utf-8") as handle:
            sources.append(handle.read())
    result = compile_sources(sources, args.package)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(result)
    print("transpiled %d source file(s) -> %s (%d lines)" % (len(sources), args.out, result.count("\n")))


if __name__ == "__main__":
    main()
