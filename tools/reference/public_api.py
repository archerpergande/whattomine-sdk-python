"""Adapt Griffe's documentation model without modifying the installed client."""

from typing import Any

from griffe import Class, Expr, ExprName, Extension, Module


class PublicAPI(Extension):
    """Present public names, inherited model fields and literal client defaults."""

    def on_package(self, *, pkg: Module, **kwargs: Any) -> None:
        if pkg.name != "unofficial_whattomine":
            return
        for name in pkg.exports or ():
            if not isinstance(name, str) or name == "exceptions":
                continue
            cls = pkg[name].final_target
            for field in cls.attributes.values():
                self._public_names(field.annotation, pkg)
            for base in cls.resolved_bases:
                if base.name in {"Hardware", "StatsHistory"}:
                    self._inherit_fields(cls, base)

        for name in ("WhatToMine", "AsyncWhatToMine"):
            client = pkg[name].final_target
            for param in client["__init__"].parameters:
                if isinstance(param.default, ExprName):
                    param.default = pkg.modules_collection[param.default.canonical_path].value
            for resource in client.module.classes.values():
                for method in resource.functions.values():
                    self._public_names(method.returns, pkg)
                    for argument in method.parameters:
                        self._public_names(argument.annotation, pkg)

        # These error attributes are assigned from typed constructor parameters.
        for name in ("APIError", "RateLimitExceededError"):
            error = pkg["exceptions"][name]
            for param in error["__init__"].parameters:
                if param.name in error.attributes:
                    self._public_names(param.annotation, pkg)
                    error[param.name].annotation = param.annotation

    @staticmethod
    def _public_names(annotation: object, pkg: Module) -> None:
        if not isinstance(annotation, Expr):
            return
        for part in annotation.iterate():
            if isinstance(part, ExprName):
                if part.name in {"_Fee", "_Number"}:
                    # The fee is a constrained number. Its range is in the docstring.
                    part.name = str(pkg["_types.calculations._Number"].value)
                    part.parent = None
                elif part.name in (pkg.exports or ()):
                    part.parent = pkg.name

    @staticmethod
    def _inherit_fields(cls: Class, base: Class) -> None:
        if cls.docstring and base.docstring:
            fields = base.docstring.value.partition("Attributes:")[2]
            cls.docstring.value = cls.docstring.value.replace("Attributes:", "Attributes:" + fields)
