import { connection } from "next/server";

import { fetchNotes } from "@/lib/notes";

export async function NoteList() {
  // Notes change all the time, so wait for a real visitor instead of loading them at build time.
  await connection();
  const notes = await fetchNotes();

  if (notes === null) {
    return <p role="alert">Notes are not available right now. Reload to try again.</p>;
  }
  if (notes.length === 0) {
    return <p className="text-muted-foreground">No notes yet.</p>;
  }
  return (
    <ul className="flex flex-col divide-y">
      {notes.map((note) => (
        <li key={note.id} className="py-3 break-words">
          {note.body}
        </li>
      ))}
    </ul>
  );
}
