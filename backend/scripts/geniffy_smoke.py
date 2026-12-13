"""Verify Geniffy using a unique temporary space, then erase that space."""

from uuid import uuid4

from geniffy import Geniffy


def main() -> None:
    client = Geniffy()
    space_name = f"sahayak-smoke-{uuid4().hex}"
    marker = f"Sahayak temporary smoke checkpoint {uuid4().hex}"

    try:
        space = client.space(space_name)
        source = space.memories.add(
            marker,
            title="Temporary Sahayak smoke check",
            external_id=f"sahayak-smoke-{uuid4().hex}",
        )
        learned = space.sources.wait(source.id)
        if learned.status != "learned":
            raise RuntimeError("Geniffy did not finish learning the temporary checkpoint.")

        memories = space.memories.list().memories
        if not any(item.text == marker for item in memories):
            raise RuntimeError("Geniffy did not retain the temporary checkpoint.")
        briefing = space.briefing(cue="Verify the temporary Sahayak smoke checkpoint")
        if not briefing or not briefing.strip():
            raise RuntimeError("Geniffy did not return a non-empty briefing.")
        print("Geniffy smoke check passed; the temporary checkpoint was retrieved.")
    finally:
        client.forget_space(space_name)
        print("Temporary Geniffy smoke space erased.")


if __name__ == "__main__":
    main()
