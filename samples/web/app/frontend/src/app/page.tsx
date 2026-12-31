import { Suspense } from "react";

import { NoteForm } from "@/app/note-form";
import { NoteList } from "@/app/note-list";

export default function Home() {
  return (
    <main className="mx-auto flex w-full max-w-xl flex-col gap-6 px-4 py-10">
      <h1 className="text-2xl font-semibold">Notes</h1>
      <NoteForm />
      <section aria-labelledby="saved-notes" className="flex flex-col gap-2">
        <h2 id="saved-notes" className="text-lg font-medium">
          Saved notes
        </h2>
        <Suspense fallback={<p className="text-muted-foreground">Loading notes</p>}>
          <NoteList />
        </Suspense>
      </section>
    </main>
  );
}
