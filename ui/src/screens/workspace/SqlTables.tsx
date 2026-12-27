/*
 * Under an SQL problem's statement: the tables its query reads, and the examples, drawn from the
 * problem's cases so that they are never out of step with what Run tries.
 */
import type { Schemas } from "../../api/client";
import { InputTable, RowsTable } from "./RowsTable";
import { readAnswer, readRows, type SqlTable } from "./rows";

type Problem = Schemas["ProblemDetail"];

function Columns({ table }: { table: SqlTable }) {
  return (
    <figure className="mc-rows-figure">
      <figcaption>{table.name}</figcaption>
      <div className="mc-rows">
        <div className="mc-rows-scroll">
          <table aria-label={`Columns of ${table.name}`}>
            <thead>
              <tr>
                <th scope="col">Column</th>
                <th scope="col">Type</th>
              </tr>
            </thead>
            <tbody>
              {table.columns.map(({ name, type }) => (
                <tr key={name}>
                  <td>
                    {name}
                    {table.key.includes(name) && <span className="mc-rows-key">key</span>}
                  </td>
                  <td className="mc-rows-type">{type}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </figure>
  );
}

export function SqlTables({ problem }: { problem: Problem }) {
  if (!problem.sql) return null;
  const { tables, ordered } = problem.sql;
  return (
    <div className="mc-md mc-sql">
      <h2>{tables.length === 1 ? "Table" : "Tables"}</h2>
      <div className="mc-rows-row">
        {tables.map((table) => (
          <Columns key={table.name} table={table} />
        ))}
      </div>
      {problem.examples.map((example, at) => {
        const answer = readAnswer(example.expected);
        const title = problem.examples.length === 1 ? "Example" : `Example ${at + 1}`;
        return (
          <section key={example.number} aria-label={title}>
            <h2>{title}</h2>
            <div className="mc-rows-row">
              {tables.map((table, i) => (
                <InputTable key={table.name} table={table} rows={readRows(example.args[i])} />
              ))}
            </div>
            {answer && (
              <figure className="mc-rows-figure mc-rows-answer">
                <figcaption>Answer</figcaption>
                <RowsTable
                  label={`Answer of ${title.toLowerCase()}`}
                  columns={answer.columns}
                  rows={answer.rows}
                />
              </figure>
            )}
          </section>
        );
      })}
      <p className="mc-rows-note">
        {ordered ? "The order of the rows counts. " : "The rows may be in any order. "}
        The columns need these names, in any order.
      </p>
    </div>
  );
}
