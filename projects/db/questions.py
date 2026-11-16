import marimo

__generated_with = "0.24.2"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import duckdb
    import polars as pl
    import altair as alt

    return duckdb, mo


@app.cell
def _(duckdb, mo):
    database = mo.notebook_dir() / "database.duckdb"

    def ask(sql):
        with duckdb.connect(database, read_only=True) as _con:
            return _con.sql(sql).pl()

    return (ask,)


@app.cell
def _():
    as_of = "2026-10-31"
    return (as_of,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Every date window counts back from as_of, 2026-10-31. “The last 90 days” means the 90 days ending on that date (2026-08-03 to 2026-10-31).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 1. How much of its budget has each project spent?
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT p.project_id,
               p.name,
               p.budget,
               coalesce(sum(e.amount), 0) AS spent,
               round(100.0 * coalesce(sum(e.amount), 0) / p.budget, 1) AS pct_spent
        FROM projects p
        LEFT JOIN expenses e USING (project_id)
        GROUP BY p.project_id, p.name, p.budget
        ORDER BY pct_spent DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Reading “spent” as all expenses on record, Service Desk Reply Assistant (project 3) has spent the largest share of its budget, $61,374 against $30,000 (204.6%), while every other project has spent under 30% and projects 11 and 12 have spent nothing (0%).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 2. Which tasks are overdue, and who owns them?
    """)
    return


@app.cell
def _(as_of, ask):
    ask(f"""
        SELECT t.task_id,
               pr.name AS project,
               t.description,
               t.due_date,
               coalesce(p.first_name || ' ' || p.last_name, '(unassigned)') AS assignee,
               date_diff('day', t.due_date, DATE '{as_of}') AS days_overdue
        FROM tasks t
        JOIN projects pr ON pr.project_id = t.project_id
        LEFT JOIN people p ON p.person_id = t.assignee_id
        WHERE t.completed_date IS NULL
          AND t.due_date < DATE '{as_of}'
        ORDER BY days_overdue DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Counting a task as overdue when it is not completed and its due date is before 2026-10-31, 80 tasks are overdue, 12 of them with no owner; the oldest is task 26 on Smart Intake Copilot, owned by Isabella Garcia, 310 days past its due date of 2025-12-25.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 3. How many hours a week does each person give to active projects, and who is above 40?
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT p.person_id,
               p.first_name || ' ' || p.last_name AS person,
               coalesce(v.active_hours, 0) AS active_hours
        FROM people p
        LEFT JOIN active_hours_by_person v USING (person_id)
        ORDER BY active_hours DESC
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT person_id, first_name, last_name, active_hours
        FROM active_hours_by_person
        WHERE active_hours > 40
        ORDER BY active_hours DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Counting only projects whose status is active, 13 of the 25 people have active-project hours, and three are above 40 a week: Isabella Garcia (53), Noah Williams (50) and Sofia Chen (46).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 4. Which expense categories cost more than average over the last 90 days?
    """)
    return


@app.cell
def _(as_of, ask):
    ask(f"""
        WITH totals AS (
            SELECT category, sum(amount) AS total
            FROM expenses
            WHERE expense_date >  DATE '{as_of}' - INTERVAL 90 DAY
              AND expense_date <= DATE '{as_of}'
            GROUP BY category
        )
        SELECT category,
               total,
               round((SELECT avg(total) FROM totals), 2) AS average_of_categories
        FROM totals
        WHERE total > (SELECT avg(total) FROM totals)
        ORDER BY total DESC
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Over the 90 days ending 2026-10-31 (2026-08-03 to 2026-10-31), two categories are above the category average of $44,965.25: data labeling at $66,275 and GPU cloud at $65,887.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 5. Which projects have no expenses at all?
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT p.project_id, p.name, p.status, p.start_date
        FROM projects p
        LEFT JOIN expenses e USING (project_id)
        WHERE e.expense_id IS NULL
        ORDER BY p.project_id
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Only two projects have no recorded expenses, Quick Quote Builder Pilot (ID 11) and Team Knowledge Base Refresh (ID 12), and both are still in “planned” status with start dates of 15 and 20 October 2026, so the lack of spend is expected and doesn’t suggest missing cost data.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. How many tasks and how much spending does each project have?
    """)
    return


@app.cell
def _(ask):
    ask("""
        WITH task_counts AS (
            SELECT project_id, count(*) AS n_tasks
            FROM tasks
            GROUP BY project_id
        ),
        expense_totals AS (
            SELECT project_id, sum(amount) AS total_expenses
            FROM expenses
            GROUP BY project_id
        )
        SELECT p.project_id,
               p.name,
               coalesce(tc.n_tasks, 0) AS n_tasks,
               (SELECT count(*) FROM tasks t
                WHERE t.project_id = p.project_id) AS tasks_counted_alone,
               coalesce(et.total_expenses, 0) AS total_expenses,
               (SELECT coalesce(sum(amount), 0) FROM expenses e
                WHERE e.project_id = p.project_id) AS expenses_counted_alone
        FROM projects p
        LEFT JOIN task_counts tc USING (project_id)
        LEFT JOIN expense_totals et USING (project_id)
        ORDER BY p.project_id
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT p.project_id,
               count(t.task_id) AS tasks_naive,
               sum(e.amount)    AS expenses_naive
        FROM projects p
        LEFT JOIN tasks t    USING (project_id)
        LEFT JOIN expenses e USING (project_id)
        GROUP BY p.project_id
        ORDER BY p.project_id
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Smart Intake Copilot has the most tasks (38) and Service Desk Reply Assistant the most spending ($61,374); on all 12 rows, the task count and the spending total match the same figures counted on their own, so the joins added nothing and lost nothing.

    The naive version joins tasks and expenses to projects in a single step, so each task row is repeated once for every expense row on that project. Every project with spending has 18 expense records, so task counts are inflated exactly 18× (Smart Intake Copilot shows 684 instead of 38). Expenses are multiplied by the number of tasks (Service Desk Reply Assistant shows $2,148,090 instead of $61,374, or 35×), and the two projects with no expenses show non instead of $0. That’s why the query above totals tasks and expenses separately before joining them, and why its “counted alone” columns match.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. Which tasks are assigned to someone who doesn't work on that project?
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT t.task_id,
               pr.name AS project,
               p.first_name || ' ' || p.last_name AS assignee,
               t.created_date
        FROM tasks t
        JOIN projects pr ON pr.project_id = t.project_id
        JOIN people p    ON p.person_id  = t.assignee_id
        LEFT JOIN assignments a
               ON a.project_id = t.project_id AND a.person_id = t.assignee_id
        WHERE a.person_id IS NULL
        ORDER BY t.task_id
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    As planned in Part A, the rule is broken in exactly two rows: task 1 (Smart Intake Copilot, Mateo Baker) and task 39 (Inventory Forecast Studio, Grace Adams). Neither Mateo Baker nor Grace Adams works on any active project (both show 0 hours in question 3), yet each owns one of these overdue tasks: task 1 is 109 days late and task 39 is 19 days late. Each task should be reassigned to a project member, or the person added to the project.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 8. Own question: Which projects finish their tasks on time?
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT pr.project_id,
               pr.name,
               count(*) AS completed_tasks,
               sum(CASE WHEN t.completed_date <= t.due_date THEN 1 ELSE 0 END) AS on_time,
               round(100.0 * sum(CASE WHEN t.completed_date <= t.due_date THEN 1 ELSE 0 END)
                     / count(*), 1) AS pct_on_time
        FROM tasks t
        JOIN projects pr ON pr.project_id = t.project_id
        WHERE t.completed_date IS NOT NULL
        GROUP BY pr.project_id, pr.name
        ORDER BY pct_on_time
    """)
    return


@app.cell
def _(ask):
    ask("""
        SELECT count(*) FILTER (WHERE completed_date IS NOT NULL) AS completed_tasks,
               count(*) FILTER (WHERE completed_date <= due_date) AS on_time
        FROM tasks
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Here “on time” means a task was completed on or before its due date, and only completed tasks are counted, since open overdue tasks are covered in Q2. Of the ten projects with meaningful volume, none finishes more than half its tasks on time: rates range from 12.5% for Sales Call Notes Search (1 of 8) to 50% for Returns Triage Workflow (5 of 10). Overall, only 61 of 191 completed tasks (32%) met their deadline. The two planned projects show 100%, but each has only one completed task, so those rates can’t be meaningfully compared with the rest.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## How I Know These Numbers Are Right
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Working With the Agent
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Reading It Back
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    **Question I picked:** Question 2, overdue tasks with the project name and the assignee's name. It joins three tables: `tasks`, `projects` and `people`.

    **Prediction:** Before filtering or grouping, the joins will produce 285 rows.

    **Why:** `tasks` has 285 rows. Each task belongs to exactly one project, because `project_id` is `NOT NULL` and a foreign key, so every task finds its project, and none can match twice, since `project_id` is the primary key of `projects`. Joining `projects` therefore will not change the row count. Each task has at most one assignee, and 34 tasks have none. I'll join `people` with a `LEFT JOIN`, so the unassigned tasks will remain in the results, and the count will stay at 285. With a plain `JOIN`, the 34 unassigned tasks would drop out, leaving 251.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Going Further
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Time Spent
    """)
    return


if __name__ == "__main__":
    app.run()
