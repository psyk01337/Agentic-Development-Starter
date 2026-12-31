"use server";

import { refresh } from "next/cache";
import { z } from "zod";

import { createNote } from "@/lib/notes";

const noteSchema = z
  .string()
  .trim()
  .min(1, "Write something first.")
  .max(500, "Keep it to 500 characters or fewer.");

export type NoteFormState = { status: "idle" | "saved" | "error"; message: string; body: string };

export async function saveNote(
  _previous: NoteFormState,
  formData: FormData,
): Promise<NoteFormState> {
  const body = String(formData.get("body") ?? "");
  const result = noteSchema.safeParse(body);
  if (!result.success) {
    return { status: "error", message: result.error.issues[0].message, body };
  }
  if (!(await createNote(result.data))) {
    return { status: "error", message: "Your note was not saved. Try again.", body };
  }
  refresh();
  return { status: "saved", message: "Note saved.", body: "" };
}
