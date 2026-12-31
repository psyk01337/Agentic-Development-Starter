import type { NoteRead } from "@/lib/api";

const TIMEOUT_MS = 5000;

function apiUrl(path: string): string {
  return new URL(path, process.env.API_URL ?? "http://127.0.0.1:8000").toString();
}

/** Returns null when the API cannot be reached or answers with an error. */
export async function fetchNotes(): Promise<NoteRead[] | null> {
  try {
    const response = await fetch(apiUrl("/notes"), { signal: AbortSignal.timeout(TIMEOUT_MS) });
    return response.ok ? ((await response.json()) as NoteRead[]) : null;
  } catch (error) {
    console.error("Could not load notes", error);
    return null;
  }
}

/** Returns whether the note was saved. */
export async function createNote(body: string): Promise<boolean> {
  try {
    const response = await fetch(apiUrl("/notes"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ body }),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    return response.status === 201;
  } catch (error) {
    console.error("Could not save the note", error);
    return false;
  }
}
