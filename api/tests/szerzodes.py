"""Szerződésellenőrző segéd: a válaszokat a docs/api/openapi.yaml sémáihoz méri (ADR-0004)."""

import re
from functools import cache
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

YAML = Path(__file__).parents[2] / "docs" / "api" / "openapi.yaml"
URI = "urn:rendezvenynaptar:openapi"


@cache
def szerzodes() -> dict:
    return yaml.safe_load(YAML.read_text(encoding="utf-8"))


@cache
def _registry() -> Registry:
    return Registry().with_resource(URI, Resource.from_contents(szerzodes(), default_specification=_spec()))


def _spec():
    from referencing.jsonschema import DRAFT202012

    return DRAFT202012


def _feloldott(obj: dict) -> dict:
    while "$ref" in obj:
        utvonal = obj["$ref"].removeprefix("#/").split("/")
        obj = szerzodes()
        for resz in utvonal:
            obj = obj[resz]
    return obj


def sablon(utvonal: str) -> str:
    """/api/rendezvenyek/12/kozzetetel → /api/rendezvenyek/{rendezvenyId}/kozzetetel"""
    for minta in szerzodes()["paths"]:
        regex = "^" + re.sub(r"\{[^}]+\}", "[^/]+", minta) + "$"
        if re.match(regex, utvonal):
            return minta
    raise AssertionError(f"a szerződésben nincs ilyen útvonal: {utvonal}")


def ellenoriz(valasz) -> None:
    """A válasz állapotkódja szerepel-e a szerződésben, és a törzse megfelel-e a sémának."""
    kerdes = valasz.request
    minta = sablon(kerdes.url.path)
    muvelet = szerzodes()["paths"][minta][kerdes.method.lower()]
    kod = str(valasz.status_code)
    assert kod in muvelet["responses"], f"{kerdes.method} {minta}: a {kod} nincs a szerződésben"
    leiras = _feloldott(muvelet["responses"][kod])
    if "content" not in leiras:
        assert not valasz.content, f"{minta} {kod}: a szerződés szerint nincs törzs"
        return
    [(tipus, tartalom)] = leiras["content"].items()
    if tipus == "*/*":  # a letöltött dokumentum típusa a fájltól függ (REQ-207)
        return
    assert valasz.headers["content-type"].startswith(tipus), (
        f"{minta} {kod}: {tipus} helyett {valasz.headers['content-type']}"
    )
    if not tipus.endswith("json"):  # például text/calendar: a tartalmát külön teszt ellenőrzi
        return
    sema = _abszolut(tartalom["schema"])
    Draft202012Validator(sema, registry=_registry()).validate(valasz.json())


def _abszolut(sema):
    """A '#/components/...' hivatkozásokat a regisztrált dokumentumra irányítja."""
    if isinstance(sema, dict):
        return {k: (URI + v if k == "$ref" and v.startswith("#") else _abszolut(v)) for k, v in sema.items()}
    if isinstance(sema, list):
        return [_abszolut(x) for x in sema]
    return sema
