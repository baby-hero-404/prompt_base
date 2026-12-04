# Data Science Code (NumPy, pandas, Polars)

Sources: NumPy and pandas user guides, Scientific Python Development Guide. For editing `.ipynb` files themselves, use the jupyter-notebooks skill.

## 1. Vectorise, Do Not Loop

| Slow | Fast |
|---|---|
| `for i in range(len(a)): out[i] = a[i] * 2` | `out = a * 2` |
| `df.apply(lambda r: r.price * r.qty, axis=1)` | `df["price"] * df["qty"]` |
| `df.iterrows()` to compute a column | Column arithmetic, `np.where`, `np.select`, `Series.map` with a dict |
| Python `if` per row | Boolean masks: `df.loc[df["qty"] > 0, "status"] = "open"` |
| Growing a DataFrame row by row in a loop | Collect records in a list, build once with `pd.DataFrame(records)` or `pd.concat` once |

`apply` with `axis=1` is a Python loop in disguise; use it only when no vectorised form exists.

## 2. Indexing and Copies

- Select with `.loc` (labels) / `.iloc` (positions); assign with a single `.loc[row_mask, col] = value`.
- Never chained assignment: `df[df.a > 0]["b"] = 1` silently fails to write. Under Copy-on-Write (default in pandas 3.0; opt in on 2.x with `pd.options.mode.copy_on_write = True`) it never modifies `df`.
- Treat functions as pure: take a DataFrame, return a new one; do not mutate arguments in place.
- Prefer method chaining with `assign`, `pipe`, `query` for readable transformations:

```python
def clean_orders(raw: pd.DataFrame) -> pd.DataFrame:
    return (
        raw.rename(columns=str.lower)
        .dropna(subset=["order_id"])
        .assign(total=lambda d: d["price"] * d["qty"])
        .query("total > 0")
    )
```

## 3. Data Types and Memory

- Set dtypes on read: `pd.read_csv(path, dtype={...}, parse_dates=[...])`, or read Parquet (keeps types, much faster than CSV).
- `category` for low-cardinality strings; nullable dtypes (`Int64`, `boolean`, `string`) or the pyarrow backend instead of `object`.
- Downcast large numeric columns deliberately; check `df.memory_usage(deep=True)`.
- Datetimes are timezone-aware (`utc=True`) when they cross systems.

## 4. Validate Schemas at the Edges

- Check incoming frames (columns, dtypes, ranges, nullability) with pandera, or explicit asserts in a `validate_*` function, before transformation.
- Fail fast on unexpected columns or nulls instead of letting `NaN` propagate silently.

## 5. Reproducibility

- Seed explicitly and pass generators around: `rng = np.random.default_rng(seed)`; no global `np.random.seed`.
- Pin dependencies (lockfile); record data versions or hashes alongside results.
- Move logic out of notebooks into tested modules under `src/`; notebooks only call functions and plot.
- Keep notebooks runnable top-to-bottom (restart and run all before sharing); strip outputs before committing unless they are the deliverable.

## 6. Choosing a Library

| Situation | Use |
|---|---|
| Numeric arrays, linear algebra | NumPy 2.x |
| Tabular work, existing pandas code, wide ecosystem | pandas |
| Large data on one machine, lazy queries, strict types | Polars (`scan_parquet` + lazy API) |
| SQL over files / DataFrames | DuckDB |
| Larger than memory, cluster | Dask, Spark, or push work into the database |

## 7. Typing and Testing

- Type function boundaries (`pd.DataFrame`, `npt.NDArray[np.float64]`); describe expected columns in the docstring or a pandera schema.
- Compare frames with `pandas.testing.assert_frame_equal`, arrays with `numpy.testing.assert_allclose` (never `==` on floats).
- Test transformations on small hand-built frames, including empty frames, nulls and duplicate keys.
