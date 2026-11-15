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


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 6. How many tasks and how much spending does each project have?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 7. Which tasks are assigned to someone who doesn't work on that project?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## 8. Own question:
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
