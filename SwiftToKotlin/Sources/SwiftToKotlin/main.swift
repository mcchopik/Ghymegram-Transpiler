import Foundation
import SwiftParser
import SwiftSyntax

final class KotlinEmitter: SyntaxVisitor {
    var output = ""

    init() {
        super.init(viewMode: .sourceAccurate)
    }

    override func visit(_ node: FunctionDeclSyntax) -> SyntaxVisitorContinueKind {
        let name = node.name.text
        let params = node.signature.parameterClause.parameters.map { p in
            let firstName = p.firstName.text == "_" ? "unnamed" : p.firstName.text
            return "\(firstName): \(Self.type(p.type.description))"
        }.joined(separator: ", ")
        let ret = node.signature.returnClause.map { ": " + Self.type($0.type.description) } ?? ""
        let generics = node.genericParameterClause?.parameters.map { $0.name.text }.joined(separator: ", ") ?? ""
        let prefix = generics.isEmpty ? "" : "<\(generics)> "
        output += "fun \(prefix)\(name)(\(params))\(ret) {\n"
        if let body = node.body {
            for statement in body.statements {
                output += "  " + Self.emit(statement.item) + "\n"
            }
        }
        output += "}\n"
        return .skipChildren
    }

    override func visit(_ node: VariableDeclSyntax) -> SyntaxVisitorContinueKind {
        let keyword = node.bindingSpecifier.tokenKind == .keyword(.var) ? "var" : "val"
        for binding in node.bindings {
            guard let identifier = binding.pattern.as(IdentifierPatternSyntax.self) else {
                continue
            }
            let type = binding.typeAnnotation.map { ": " + Self.type($0.type.description) } ?? ""
            let initial = binding.initializer.map { " = " + $0.value.description } ?? ""
            output += "\(keyword) \(identifier.identifier.text)\(type)\(initial)\n"
        }
        return .skipChildren
    }

    override func visit(_ node: StructDeclSyntax) -> SyntaxVisitorContinueKind {
        let generics = node.genericParameterClause?.parameters.map { $0.name.text }.joined(separator: ", ") ?? ""
        let prefix = generics.isEmpty ? "" : "<\(generics)>"
        output += "data class \(node.name.text)\(prefix)(\n"
        for member in node.memberBlock.members {
            if let variable = member.decl.as(VariableDeclSyntax.self),
               let first = variable.bindings.first,
               let identifier = first.pattern.as(IdentifierPatternSyntax.self) {
                let type = first.typeAnnotation.map { Self.type($0.type.description) } ?? "Any"
                output += "  val \(identifier.identifier.text): \(type),\n"
            }
        }
        output += ")\n"
        return .skipChildren
    }

    override func visit(_ node: EnumDeclSyntax) -> SyntaxVisitorContinueKind {
        output += "enum class \(node.name.text) {\n"
        for member in node.memberBlock.members {
            if let caseDecl = member.decl.as(EnumCaseDeclSyntax.self) {
                for element in caseDecl.elements {
                    output += "  \(element.name.text),\n"
                }
            }
        }
        output += "}\n"
        return .skipChildren
    }

    static func type(_ swift: String) -> String {
        let table = ["Int": "Int", "String": "String", "Bool": "Boolean", "Double": "Double", "Float": "Float", "Void": "Unit", "CGFloat": "Float"]
        for key in table.keys where swift.hasPrefix(key) {
            return table[key] ?? swift
        }
        return swift
    }

    static func emit(_ item: CodeBlockItemSyntax.Item) -> String {
        return item.description
    }
}

let arguments = CommandLine.arguments
guard arguments.count >= 2 else {
    FileHandle.standardError.write(Data("usage: SwiftToKotlin <file.swift> ...\n".utf8))
    exit(2)
}

for path in arguments.dropFirst() {
    guard let source = try? String(contentsOfFile: path, encoding: .utf8) else {
        continue
    }
    let parsed = Parser.parse(source: source)
    let emitter = KotlinEmitter()
    emitter.walk(parsed)
    print(emitter.output)
}
