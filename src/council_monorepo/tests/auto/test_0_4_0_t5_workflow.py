"""AUTO 0.4.0 T5: a Task from `DRAFT` to `COMPLETED` (R21-R28)."""

from __future__ import annotations

import pytest

from council_monorepo.tests.auto.task_repo import OPERATOR, TaskRepo
from council_monorepo.tests.auto.texts import unbuilt


@pytest.fixture
def repo(tmp_path):
    return TaskRepo(tmp_path)


@unbuilt("T5")
def test_r21_only_the_author_moves_a_task_one_status_at_a_time(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.refused("status", name, "REVIEW", agent="enoch")
    repo.refused("status", name, "WIP", agent="hamilton")
    repo.ok("status", name, "REVIEW", agent="hamilton")
    repo.refused("status", name, "COMPLETED", agent="hamilton")
    repo.refused("status", name, "DRAFT", agent="hamilton")
    repo.ok("status", name, "WIP", agent="hamilton")
    repo.ok("status", name, "COMPLETED", agent="hamilton")
    task = repo.show(name)
    assert task["status"] == "COMPLETED" and task["waits_for"] is None
    repo.refused("status", name, "WIP", agent="hamilton")
    repo.refused("ask", name, "Which?", agent="hamilton")
    repo.refused("hold", name, "Too late")


@unbuilt("T5")
@pytest.mark.parametrize(("command", "item"), [("ask", "Q1"), ("propose", "P1")])
def test_r21_an_open_question_or_proposal_blocks_completion(repo, command, item):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("status", name, "REVIEW", agent="hamilton")
    repo.ok("status", name, "WIP", agent="hamilton")
    repo.ok(command, name, "This way?", agent="hamilton")
    repo.refused("status", name, "COMPLETED", agent="hamilton")
    repo.ok("answer", name, item, "Yes", agent="enoch")
    repo.ok("status", name, "COMPLETED", agent="hamilton")


@unbuilt("T5")
def test_r22_a_question_waits_for_the_owner_then_the_author(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("ask", name, "First?", agent="hamilton")
    repo.ok("ask", name, "Second?", agent="hamilton")
    assert repo.show(name)["waits_for"] == "owner"
    repo.refused("answer", name, "Q1", "Me", agent="rosalind")
    repo.refused("answer", name, "Q1", "Me", agent="hamilton")
    repo.ok("answer", name, "Q1", "One", agent="enoch")
    assert repo.show(name)["waits_for"] == "owner"
    repo.ok("answer", name, "Q2", "Two")  # an Operator can always answer
    task = repo.show(name)
    assert task["waits_for"] == "author"
    found = [(q["id"], q["text"], q["answer"]) for q in task["questions"]]
    assert found == [("Q1", "First?", "One"), ("Q2", "Second?", "Two")]


@unbuilt("T5")
def test_r22_a_question_can_wait_for_the_operator(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("ask", name, "Which?", "--of", "operator", agent="hamilton")
    assert repo.show(name)["waits_for"] == "operator"
    repo.refused("answer", name, "Q1", "Me", agent="enoch")
    repo.ok("answer", name, "Q1", "This one")
    assert repo.show(name)["waits_for"] == "author"

    owned = repo.create("hamilton")  # its owner is the Operator
    repo.ok("ask", owned, "Which?", agent="hamilton")
    assert repo.show(owned)["waits_for"] == "operator"


@unbuilt("T5")
def test_r22_a_task_waits_for_the_operator_first(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("ask", name, "Operator?", "--of", "operator", agent="hamilton")
    repo.ok("ask", name, "Owner?", agent="hamilton")
    assert repo.show(name)["waits_for"] == "operator"
    repo.refused("answer", name, "Q2", "Mine", agent="enoch")
    repo.ok("answer", name, "Q1", "One")
    assert repo.show(name)["waits_for"] == "owner"
    repo.ok("propose", name, "This?", "--of", "operator", agent="enoch")
    assert repo.show(name)["waits_for"] == "operator"
    repo.ok("answer", name, "P1", "Yes")
    repo.ok("answer", name, "Q2", "Two", agent="enoch")
    assert repo.show(name)["waits_for"] == "author"


@unbuilt("T5")
def test_r22_an_owner_who_is_the_author_asks_the_operator(repo):
    name = repo.create("hamilton", agent="hamilton")
    repo.ok("ask", name, "Which?", agent="hamilton")
    assert repo.show(name)["waits_for"] == "operator"
    repo.refused("answer", name, "Q1", "Mine", agent="hamilton")
    repo.ok("answer", name, "Q1", "This one")
    assert repo.show(name)["waits_for"] == "author"


@unbuilt("T5")
def test_r22_r23_other_agents_cannot_change_what_a_task_waits_for(repo):
    name = repo.create("hamilton", "--reviewers", "rosalind", agent="enoch")
    repo.refused("ask", name, "Which?", agent="rosalind")
    repo.refused("propose", name, "This?", agent="rosalind")
    repo.refused("wait", name, "operator", agent="rosalind")
    repo.ok("wait", name, "owner", agent="hamilton")
    repo.ok("wait", name, "author", agent="enoch")
    repo.ok("wait", name, "operator")


@unbuilt("T5")
def test_r23_wait_is_refused_while_a_question_is_open(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("ask", name, "Which?", "--of", "operator", agent="hamilton")
    repo.refused("wait", name, "author", agent="hamilton")
    repo.ok("answer", name, "Q1", "This one")
    repo.ok("wait", name, "owner", agent="hamilton")


@unbuilt("T5")
def test_r23_a_task_waits_for_every_named_task(repo):
    first, second = repo.create("hamilton"), repo.create("rosalind")
    last = repo.create("enoch", "--waits-for", first, second)
    repo.complete(first, "hamilton")
    assert repo.show(last)["waits_for"] != "author"
    repo.complete(second, "rosalind")
    assert repo.show(last)["waits_for"] == "author"
    repo.ok("wait", last, "operator", agent="enoch")
    assert repo.show(last)["waits_for"] == "operator"


@unbuilt("T5")
def test_r23_a_circle_of_waiting_tasks_is_refused(repo):
    first = repo.create("hamilton")
    second = repo.create("rosalind", "--waits-for", first)
    third = repo.create("enoch", "--waits-for", second)
    repo.refused("wait", first, first, agent="hamilton")
    repo.refused("wait", first, second, agent="hamilton")
    repo.refused("wait", first, third, agent="hamilton")
    assert repo.show(first)["waits_for"] == "author"


@unbuilt("T5")
def test_r24_only_an_operator_releases_a_held_task(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("hold", name, "Wait for the review", agent="hamilton")
    assert repo.show(name)["held"] == "Wait for the review"
    repo.refused("release", name, agent="hamilton")
    repo.refused("release", name, agent="enoch")
    repo.ok("release", name)
    assert repo.show(name)["held"] is None


@unbuilt("T5")
def test_r25_an_agent_at_a_terminal_records_the_operators_words(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("hold", name, "Wait", agent="hamilton")
    repo.refused("release", name, "--operator", "@nobody", agent="hamilton")
    repo.ok("release", name, "--operator", OPERATOR, agent="hamilton")
    task = repo.show(name)
    assert task["held"] is None
    assert task["history"][-1]["actor"] == OPERATOR


@unbuilt("T5")
def test_r25_a_dispatch_session_cannot_act_as_the_operator(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("hold", name, "Wait", agent="hamilton")
    flag = ("--operator", OPERATOR)
    dispatched = {"COUNCIL_DISPATCH": "1"}
    repo.refused("release", name, agent="hamilton", **dispatched)
    repo.refused("release", name, *flag, agent="hamilton", **dispatched)
    repo.refused("release", name, **dispatched)
    repo.refused("dispatch", "on", *flag, agent="hamilton", **dispatched)
    repo.refused("dispatch", "off", **dispatched)


@unbuilt("T5")
def test_r26_list_filters_and_families(repo):
    parent = repo.create("hamilton", agent="enoch")
    child = repo.create("rosalind", "--from", parent, agent="hamilton")
    grandchild = repo.create("enoch", "--from", child, agent="rosalind")
    other = repo.create("jefferson")
    for name in (parent, child, grandchild):
        assert set(repo.show(name)["family"]) == {parent, child, grandchild}
    assert repo.show(other)["family"] == [other]
    repo.ok("ask", child, "Which?", "--of", "operator", agent="rosalind")
    repo.ok("hold", other, "Later")
    assert set(repo.list("--waiting-for", "operator")) == {child}
    assert set(repo.list("--held")) == {other}


@unbuilt("T5")
def test_r27_every_change_is_in_the_history(repo):
    name = repo.create("hamilton", agent="enoch")
    repo.ok("status", name, "REVIEW", agent="hamilton")
    repo.ok("ask", name, "Which?", agent="hamilton")
    repo.ok("answer", name, "Q1", "This one")
    history = repo.show(name)["history"]
    actors = [entry["actor"] for entry in history]
    assert actors == ["enoch", "hamilton", "hamilton", OPERATOR]
    times = [entry["time"] for entry in history]
    assert all(times) and times == sorted(times)


@unbuilt("T5")
def test_r28_reviewers_are_never_waited_for(repo):
    name = repo.create("hamilton", "--reviewers", "rosalind", agent="enoch")
    repo.refused("status", name, "REVIEW", agent="rosalind")
    repo.ok("status", name, "REVIEW", agent="hamilton")
    assert repo.show(name)["waits_for"] == "author"
