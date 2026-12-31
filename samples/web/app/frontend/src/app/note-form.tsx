"use client";

import { useActionState } from "react";

import { saveNote, type NoteFormState } from "@/app/actions";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

const initialState: NoteFormState = { status: "idle", message: "", body: "" };

export function NoteForm() {
  const [state, action, pending] = useActionState(saveNote, initialState);
  const failed = state.status === "error";

  return (
    <form action={action} className="flex flex-col gap-2">
      <Label htmlFor="body">New note</Label>
      <div className="flex gap-2">
        <Input
          id="body"
          name="body"
          autoComplete="off"
          defaultValue={state.body}
          key={state.body}
          aria-invalid={failed}
          aria-describedby="note-status"
        />
        <Button type="submit" disabled={pending}>
          {pending ? "Saving" : "Save"}
        </Button>
      </div>
      <p
        id="note-status"
        role="status"
        className={failed ? "min-h-5 text-sm text-destructive" : "min-h-5 text-sm"}
      >
        {pending ? "" : state.message}
      </p>
    </form>
  );
}
