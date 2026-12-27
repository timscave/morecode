import type { Row, SqlTable } from "./rows";
import { cellText, isNumeric } from "./rows";
import "./sql.css";

/** Rows drawn at most: an answer may have thousands. */
const DRAWN = 200;

/** What is said of some rows, beside them: by a sign and in words, not by the colour alone. */
export interface Marks {
  readonly rows: ReadonlySet<number>;
  readonly as: "missing" | "unexpected" | "misplaced";
}

const SIGNS = { missing: "−", unexpected: "+", misplaced: "↕" } as const;
const WORDS = { missing: "Missing", unexpected: "Unexpected", misplaced: "Out of order" } as const;

/** Rows as a table: a table of the input, the expected answer or the one a query gave. */
export function RowsTable({
  label,
  columns,
  rows,
  marks,
}: {
  label: string;
  columns: readonly string[];
  rows: readonly Row[];
  marks?: Marks | undefined;
}) {
  const marked = marks !== undefined && marks.rows.size > 0 ? marks : undefined;
  const numeric = columns.map((_, at) => isNumeric(rows, at));
  const left = rows.length - DRAWN;
  return (
    <div className="mc-rows">
      {/* biome-ignore lint/a11y/noNoninteractiveTabindex: a wide table scrolls, by the keyboard too. */}
      <div className="mc-rows-scroll" tabIndex={0}>
        <table aria-label={label}>
          <thead>
            <tr>
              {marked && (
                <th scope="col" className="mc-rows-mark">
                  <span className="mc-sr-only">Difference</span>
                </th>
              )}
              {columns.map((column, at) => (
                <th key={column} scope="col" className={numeric[at] ? "mc-rows-number" : undefined}>
                  {column}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.slice(0, DRAWN).map((row, at) => {
              const here = marked?.rows.has(at) ? marked.as : undefined;
              return (
                // biome-ignore lint/suspicious/noArrayIndexKey: rows have no key of their own, and never move.
                <tr key={at} data-mark={here}>
                  {marked && (
                    <td className="mc-rows-mark">
                      {here && (
                        <>
                          <span aria-hidden="true">{SIGNS[here]}</span>
                          <span className="mc-sr-only">{WORDS[here]}</span>
                        </>
                      )}
                    </td>
                  )}
                  {columns.map((column, i) => {
                    const value = row[i];
                    return (
                      <td key={column} className={numeric[i] ? "mc-rows-number" : undefined}>
                        {value == null ? (
                          <span className="mc-rows-null">NULL</span>
                        ) : (
                          cellText(value)
                        )}
                      </td>
                    );
                  })}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      {rows.length === 0 && <p className="mc-rows-note">No rows</p>}
      {left > 0 && (
        <p className="mc-rows-note">
          {left} more {left === 1 ? "row" : "rows"} not shown
        </p>
      )}
    </div>
  );
}

/** The rows of a table of the input, under its name. */
export function InputTable({ table, rows }: { table: SqlTable; rows: readonly Row[] }) {
  return (
    <figure className="mc-rows-figure">
      <figcaption>{table.name}</figcaption>
      <RowsTable
        label={`Rows of ${table.name}`}
        columns={table.columns.map(({ name }) => name)}
        rows={rows}
      />
    </figure>
  );
}
