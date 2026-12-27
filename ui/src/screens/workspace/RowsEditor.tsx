import { Plus, X } from "lucide-react";
import type { Cells, SqlTable } from "./rows";
import "./sql.css";

/** One table of a test case, edited cell by cell; an empty cell is NULL. */
export function RowsEditor({
  table,
  cells,
  onChange,
}: {
  table: SqlTable;
  cells: Cells;
  onChange: (cells: Cells) => void;
}) {
  const { name, columns } = table;
  const type = (row: number, column: number, text: string) =>
    onChange(
      cells.map((one, at) =>
        at === row ? columns.map((_, i) => (i === column ? text : (one[i] ?? ""))) : one,
      ),
    );
  return (
    <fieldset className="mc-rows-figure mc-rows-edit">
      <legend>{name}</legend>
      <div className="mc-rows">
        <div className="mc-rows-scroll">
          <table aria-label={`Rows of ${name}`}>
            <thead>
              <tr>
                {columns.map((column) => (
                  <th key={column.name} scope="col">
                    {column.name} <small>{column.type}</small>
                  </th>
                ))}
                <th scope="col">
                  <span className="mc-sr-only">Remove</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {cells.map((row, at) => (
                // biome-ignore lint/suspicious/noArrayIndexKey: a row is what is in it; each cell is controlled.
                <tr key={at}>
                  {columns.map((column, i) => (
                    <td key={column.name}>
                      <input
                        aria-label={`${name}, row ${at + 1}, ${column.name}`}
                        placeholder="NULL"
                        spellCheck={false}
                        autoComplete="off"
                        value={row[i] ?? ""}
                        onChange={(event) => type(at, i, event.target.value)}
                      />
                    </td>
                  ))}
                  <td>
                    <button
                      type="button"
                      className="mc-rows-remove"
                      aria-label={`Remove row ${at + 1} of ${name}`}
                      onClick={() => onChange(cells.filter((_, other) => other !== at))}
                    >
                      <X aria-hidden="true" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <button
          type="button"
          className="mc-rows-add"
          aria-label={`Add a row to ${name}`}
          onClick={() => onChange([...cells, columns.map(() => "")])}
        >
          <Plus aria-hidden="true" />
          Add row
        </button>
      </div>
    </fieldset>
  );
}
