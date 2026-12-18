"""Rule-grounded answers for the Sahayak assistant."""

from app.rules.matcher import load_scheme_rules, match_schemes
from app.schemas.case import (
    AssistantCitation,
    AssistantRequest,
    AssistantResponse,
    AssistantScheme,
    AssistantSchemesResponse,
    CaseRecord,
)


def list_assistant_schemes() -> AssistantSchemesResponse:
    return AssistantSchemesResponse(
        schemes=[
            AssistantScheme(id=rule.id, name=rule.name)
            for rule in load_scheme_rules()
        ],
    )


def _find_rule(scheme_id: str):
    return next(
        (rule for rule in load_scheme_rules() if rule.id == scheme_id),
        None,
    )


def _eligibility_answer(match) -> str:
    cycle_warning = ""
    if match.cycle_status != "current":
        cycle_warning = (
            f" The current cycle is {match.cycle_status}; operator verification "
            "is required before application."
        )
    if match.status == "possible_match":
        return (
            f"Based on the current profile answers, {match.name} is a possible "
            "match. This is not a confirmed eligibility decision. Review the "
            "cited conditions and have an operator verify the official rules."
            f"{cycle_warning}"
        )
    if match.status == "does_not_match_known_answers":
        unmet = [
            condition.label
            for condition in match.conditions
            if condition.result == "not_met"
        ]
        details = "; ".join(unmet)
        return (
            f"Based on the known answers, {match.name} does not match the "
            f"reviewed rules: {details}. Confirm the answers with an operator "
            f"before taking action.{cycle_warning}"
        )

    unknown = [
        condition
        for condition in match.conditions
        if condition.result == "unknown"
    ]
    next_steps = "; ".join(
        condition.next_step
        for condition in unknown
        if condition.next_step
    )
    answer = (
        f"More information is needed before assessing {match.name}. "
        "The profile has unanswered or conflicting details."
    )
    if cycle_warning:
        answer += cycle_warning
    if next_steps:
        answer += f" Next steps: {next_steps}"
    return answer


def _application_answer(match) -> str:
    documents = ", ".join(
        document.replace("_", " ") for document in match.required_documents
    )
    cycle_step = (
        "Check the current cycle and official instructions on the portal "
        "before continuing."
    )
    if match.cycle_status != "current":
        cycle_step = (
            f"Stop and have an operator verify the current cycle; the catalog "
            f"marks it {match.cycle_status}."
        )
    return (
        f"Application steps for {match.name}: "
        f"1. {cycle_step} "
        "2. Confirm the profile facts and resolve any operator-review conflicts. "
        f"3. Prepare the reviewed documents: {documents}. "
        "4. Open the official application page linked below and follow its "
        "current instructions. "
        "5. Submit only through the official portal and keep the confirmation "
        "or receipt. Sahayak does not submit applications or verify a final "
        "decision."
    )


def _document_answer(match) -> str:
    documents = ", ".join(
        document.replace("_", " ") for document in match.required_documents
    )
    return (
        f"The reviewed document checklist for {match.name} is: {documents}. "
        "Document status is only a profile preview; verify originals and "
        "current portal instructions with an operator."
    )


def answer_assistant(request: AssistantRequest) -> AssistantResponse:
    if request.profile is None:
        return AssistantResponse(
            answer=(
                "Complete and review the temporary profile below so I can "
                "answer from your profile."
            ),
            needs_profile=True,
        )

    rule = _find_rule(request.scheme_id) if request.scheme_id else None
    if rule is None:
        return AssistantResponse(
            answer="Choose a scheme from the list so I can answer about it.",
            needs_scheme=True,
        )

    profile = request.profile
    case = CaseRecord(
        case_id="ASSISTANT-PREVIEW",
        synthetic=True,
        program_area="student_support",
        workflow_stage="intake",
        fields=profile.profile_fields(),
        documents=dict(profile.documents),
        review_flags=[],
    )
    match = next(
        result
        for result in match_schemes(case).matches
        if result.id == rule.id
    )

    question = request.question.lower()
    if any(
        word in question
        for word in ("eligib", "qualif", "can i", "am i")
    ):
        answer = _eligibility_answer(match)
    elif any(
        word in question
        for word in ("apply", "application", "how do i")
    ):
        answer = _application_answer(match)
    elif any(
        word in question
        for word in ("document", "documents", "paper", "proof")
    ):
        answer = _document_answer(match)
    else:
        answer = (
            f"{_eligibility_answer(match)} "
            f"{_application_answer(match)}"
        )

    citations = [
        AssistantCitation(label="Eligibility source", url=match.source_url),
        AssistantCitation(
            label="Documents / portal source",
            url=match.documents_source_url,
        ),
        AssistantCitation(
            label="Application page",
            url=match.application_url,
        ),
    ]
    return AssistantResponse(
        answer=answer,
        scheme_id=match.id,
        scheme_name=match.name,
        citations=citations,
    )
