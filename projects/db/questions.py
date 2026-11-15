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

    return


@app.cell
def _():
    as_of = "2026-10-31"
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Every date window counts back from as_of, 2026-10-31. “The last 90 days” means the 90 days ending on that date (2026-08-03 to 2026-10-31).
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## How much of its budget has each project spent?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Which tasks are overdue, and who owns them?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## How many hours a week does each person give to active projects, and who is above 40?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Which expense categories cost more than average over the last 90 days?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Which projects have no expenses at all?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## How many tasks and how much spending does each project have?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Which tasks are assigned to someone who doesn't work on that project?
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Own question:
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
