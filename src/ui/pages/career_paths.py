import streamlit as st

STATE_LABEL = {"done": "Already done", "current": "Studying now", "upcoming": "Still to come"}


def _load():
    """Load the career data once. Returns (careers, prerequisites, curriculum, problems)."""
    from src.data.careers import load_careers, load_curriculum, load_prerequisites, validate
    careers, p1 = load_careers()
    prereqs, p2 = load_prerequisites()
    try:
        curriculum = load_curriculum()
    except Exception as e:
        return [], [], None, p1 + p2 + [f"curriculum.json could not be read: {e}"]
    return careers, prereqs, curriculum, p1 + p2 + validate(careers, prereqs, curriculum)


def _current_semester():
    """The semester the student has selected in the sidebar, as a number."""
    sel = st.session_state.get("selection") or {}
    digits = "".join(ch for ch in str(sel.get("semester", "")) if ch.isdigit())
    return int(digits) if digits else None


def _subject_block(subject, graph, prereq_reasons, focus_modules):
    """One subject inside a stage."""
    from src.data.careers import blocked_by, unlocks

    state = subject.get("state")
    tag = " · ".join(filter(None, [
        "Core" if subject["is_core"] else "Supporting",
        f"{subject['year']}, {subject['semester']}",
        STATE_LABEL.get(state, ""),
    ]))
    with st.container(border=True):
        st.markdown(f"**{subject['code']} — {subject['name']}**")
        st.caption(tag)

        needs = blocked_by(subject["code"], graph)
        if needs:
            for n in needs:
                reason = prereq_reasons.get((n, subject["code"]), "")
                st.markdown(f"Needs **{n}** first." + (f" {reason}." if reason else ""))
        else:
            st.markdown("No prerequisites — you can start this one straight away.")

        opens = unlocks(subject["code"], graph)
        if opens:
            st.caption("Opens up: " + ", ".join(opens))

        focus = [(m["id"], m["title"], focus_modules.get(m["id"], "")) for m in subject["modules"]]
        starred = [f for f in focus if f[2]]
        with st.expander(f"Modules in this subject ({len(subject['modules'])})"):
            for mid, title, why in focus:
                if why:
                    st.markdown(f"**{title}** — {why}")
                else:
                    st.markdown(f"{title}")
                st.caption(mid)
        if starred:
            st.caption("Pay most attention to: " + ", ".join(t for _, t, _ in starred))


def _career_paths_tab(careers, prereqs, curriculum):
    from src.data.careers import learning_path, next_up, progress, to_dot

    st.write("Pick the job you are aiming for. The path below is built from your own curriculum: "
             "which subjects you need, and which ones have to come first.")

    names = {c["name"]: c for c in careers}
    chosen = st.selectbox("Which profession are you aiming for?", list(names))
    career = names[chosen]

    st.markdown(f"**{career['name']}** — {career['summary']}")
    if career["titles"]:
        st.caption("Roles advertised as: " + ", ".join(career["titles"]))

    stages, graph = learning_path(career, curriculum, prereqs)
    if not stages:
        st.warning("No subjects are mapped to this career yet.")
        return

    semester = _current_semester()
    stages = progress(stages, semester)
    reasons = {(p["from"], p["to"]): p["reason"] for p in prereqs}
    total = sum(len(s) for s in stages)

    a, b, c = st.columns(3)
    a.metric("Subjects on this path", total)
    b.metric("Stages", len(stages))
    if semester:
        done = sum(1 for stage in stages for s in stage if s.get("state") == "done")
        c.metric("Already behind you", f"{done} of {total}")

    st.divider()
    st.markdown("**The order to learn them in**")
    st.caption("An arrow means the subject it points from has to come first. Green is a subject "
               "your selected semester has already passed.")
    st.graphviz_chart(to_dot(career, stages, graph), use_container_width=True)

    if semester:
        nxt = next_up(stages)
        if nxt:
            st.info("Focus next on: " + ", ".join(f"{s['code']} {s['name']}" for s in nxt))

    st.divider()
    for i, stage in enumerate(stages, 1):
        st.markdown(f"**Stage {i}**")
        cols = st.columns(min(len(stage), 3))
        for col, subject in zip(cols * ((len(stage) // 3) + 1), stage):
            with col:
                _subject_block(subject, graph, reasons, career["focus_modules"])

    if career["beyond_syllabus"]:
        st.divider()
        st.markdown("**Worth learning outside the syllabus**")
        st.caption("These are not taught as subjects in the curriculum, but employers expect them "
                   "for this role.")
        st.markdown("\n".join(f"- {s}" for s in career["beyond_syllabus"]))


def _all_careers_tab(careers, prereqs, curriculum):
    from src.data.careers import subject_index

    st.write("Every profession this programme prepares you for, and the subjects each one leans on.")

    index = subject_index(curriculum)
    order = sorted(index, key=lambda c: index[c]["order"])

    rows = []
    for code in order:
        row = {"Subject": f"{code} {index[code]['name']}", "Semester": index[code]["semester"]}
        for c in careers:
            row[c["name"]] = "Core" if code in c["core"] else ("Supporting" if code in c["supporting"] else "")
        rows.append(row)

    try:
        import pandas as pd
        st.dataframe(pd.DataFrame(rows).set_index("Subject"), use_container_width=True)
    except Exception:
        st.table(rows)

    st.divider()
    st.markdown("**What each one does**")
    for c in careers:
        with st.container(border=True):
            st.markdown(f"**{c['name']}**")
            st.write(c["summary"])
            st.caption("Core subjects: " + ", ".join(c["core"]))


def show_career_paths():
    """Career paths and the all-professions matrix. Safe to call from any page or tab."""
    careers, prereqs, curriculum, problems = _load()

    if not careers or curriculum is None:
        st.error("The career data could not be loaded.")
        for p in problems:
            st.caption(p)
        return

    if problems:
        st.warning(f"{len(problems)} problem(s) in the career data - what follows may be incomplete.")
        with st.expander("What is wrong"):
            for p in problems:
                st.markdown(f"- {p}")

    tab_path, tab_all = st.tabs(["Your Path", "All Professions"])
    with tab_path:
        _career_paths_tab(careers, prereqs, curriculum)
    with tab_all:
        _all_careers_tab(careers, prereqs, curriculum)
