"""Evaluate case fields against explicit scheme conditions; never infer eligibility."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.case import (
    CaseRecord,
    RuleConditionResult,
    SchemeMatch,
    SchemeMatchesResponse,
)

RuleOperator = Literal["eq", "in", "gte", "lte"]
ConditionValue = str | int | float | bool | list[str | int]


class RuleCondition(BaseModel):
    model_config = ConfigDict(extra="forbid")

    field: str
    operator: RuleOperator
    value: ConditionValue
    label: str
    source_url: str
    source_section: str
    exceptions: str | None = None
    next_step: str | None = None


class SchemeRule(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    district_scope: str
    source_url: str
    documents_source_url: str
    current_cycle_source_url: str
    checked_on: str
    version: str
    benefit_summary: str
    application_url: str
    cycle_status: Literal["current", "unverified", "expired"]
    active_cycle: str
    active_from: str | None = None
    active_until: str | None = None
    next_review_due: str
    reviewer: str
    required_documents: list[str]
    conditions: list[RuleCondition] = Field(min_length=1)


_RULES_FILE = Path(__file__).with_name("schemes.json")


@lru_cache(maxsize=1)
def load_scheme_rules() -> tuple[SchemeRule, ...]:
    raw_rules = json.loads(_RULES_FILE.read_text(encoding="utf-8"))
    rules = tuple(SchemeRule.model_validate(rule) for rule in raw_rules)
    if not rules:
        raise ValueError("The reviewed scheme catalog is empty.")
    return rules


def _condition_result(
    condition: RuleCondition, fields: dict[str, str | int | float | bool | None]
) -> RuleConditionResult:
    actual = fields.get(condition.field)
    if actual is None:
        return RuleConditionResult(
            field=condition.field,
            label=condition.label,
            result="unknown",
            source_url=condition.source_url,
            source_section=condition.source_section,
            exceptions=condition.exceptions,
            next_step=condition.next_step,
        )

    expected = condition.value
    if condition.operator == "eq":
        same_type = type(actual) is type(expected)
        same_number = (
            type(actual) in (int, float)
            and type(expected) in (int, float)
            and actual == expected
        )
        matched = (same_type and actual == expected) or same_number
    elif condition.operator == "in":
        matched = isinstance(expected, list) and (
            actual in expected
            or str(actual) in {str(value) for value in expected}
        )
    elif condition.operator in ("gte", "lte"):
        numeric_actual = type(actual) in (int, float)
        numeric_expected = type(expected) in (int, float)
        if not numeric_actual or not numeric_expected:
            return RuleConditionResult(
                field=condition.field,
                label=condition.label,
                result="unknown",
                observed_value=actual,
                source_url=condition.source_url,
                source_section=condition.source_section,
                exceptions=condition.exceptions,
                next_step=condition.next_step,
            )
        matched = (
            actual >= expected
            if condition.operator == "gte"
            else actual <= expected
        )
    else:
        raise ValueError(f"Unsupported scheme rule operator: {condition.operator}")

    return RuleConditionResult(
        field=condition.field,
        label=condition.label,
        result="met" if matched else "not_met",
        observed_value=actual,
        source_url=condition.source_url,
        source_section=condition.source_section,
        exceptions=condition.exceptions,
        next_step=condition.next_step,
    )


def _operator_review_required(case: CaseRecord) -> bool:
    if any(flag.get("type") == "field_mismatch" for flag in case.review_flags):
        return True
    declared = case.fields.get("declared_residence_state")
    document = case.fields.get("document_residence_state")
    confirmed = case.fields.get("residence_state")
    return (
        confirmed is None
        and declared is not None
        and document is not None
        and declared != document
    )


def match_schemes(case: CaseRecord) -> SchemeMatchesResponse:
    results: list[SchemeMatch] = []
    for rule in load_scheme_rules():
        conditions = [
            _condition_result(condition, case.fields)
            for condition in rule.conditions
        ]
        if any(result.result == "not_met" for result in conditions):
            status = "does_not_match_known_answers"
        elif any(result.result == "unknown" for result in conditions):
            status = "needs_more_information"
        else:
            status = "possible_match"

        results.append(
            SchemeMatch(
                id=rule.id,
                name=rule.name,
                district_scope=rule.district_scope,
                source_url=rule.source_url,
                documents_source_url=rule.documents_source_url,
                current_cycle_source_url=rule.current_cycle_source_url,
                checked_on=rule.checked_on,
                version=rule.version,
                benefit_summary=rule.benefit_summary,
                application_url=rule.application_url,
                cycle_status=rule.cycle_status,
                active_cycle=rule.active_cycle,
                active_from=rule.active_from,
                active_until=rule.active_until,
                next_review_due=rule.next_review_due,
                reviewer=rule.reviewer,
                required_documents=rule.required_documents,
                document_status={
                    document: (
                        "present"
                        if case.documents.get(document) == "present"
                        else "missing"
                        if case.documents.get(document) == "missing"
                        else "not_checked"
                    )
                    for document in rule.required_documents
                },
                conditions=conditions,
                status=status,
                operator_review_required=_operator_review_required(case),
                notice=(
                    "This is rule-based screening, not an eligibility decision or "
                    "promise of approval. Verify the cited current order and have "
                    "the operator review the application."
                ),
            )
        )
    return SchemeMatchesResponse(case_id=case.case_id, matches=results)
