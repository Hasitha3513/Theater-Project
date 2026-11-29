"use client";
import { useState, useEffect, useRef, useCallback } from "react";
import Link from "next/link";
import type { Hold } from "../lib/inventory";
import {
	operationalQuoteHold,
	issueOperationalQuote,
	operationalQuoteBody,
} from "../lib/commercial-quotes";
import { roomRequest, RoomRequestError } from "../lib/rooms";
import {
	cinemaBooking,
	cinemaId,
	cinemaPath,
	cinemaStaffCall,
} from "../lib/booking-cinema-journey";
import { bankAmount } from "../lib/trusted-bank";
import { TrustedBankWorkflow } from "./trusted-bank-workflow";
import { Button, Card, SelectField } from "./primitives";
import type { StaffBooking } from "../lib/staff-bookings";

type Roster = {
	bookingId: string;
	bookingRevision: number;
	revision: number;
	initialized: boolean;
	remaining: number;
	entries: { id: string; label: string; kind: string }[];
	permittedActions: string[];
};
function roster(value: unknown, id: string): Roster {
	const v = value as Roster;
	if (
		!v ||
		v.bookingId !== id ||
		!Number.isSafeInteger(v.bookingRevision) ||
		!Number.isSafeInteger(v.revision) ||
		typeof v.initialized !== "boolean" ||
		!Number.isSafeInteger(v.remaining) ||
		!Array.isArray(v.entries) ||
		!v.entries.every(
			(e) => cinemaId.test(e.id) && typeof e.label === "string",
		) ||
		!Array.isArray(v.permittedActions)
	)
		throw Error("Invalid roster");
	return v;
}
function notice(e: unknown) {
	return e instanceof RoomRequestError
		? `Request ${e.status}. Refresh current state; an uncertain command must be retried with the same key.`
		: "Unavailable. Refresh current state before retrying.";
}
export function BookingCinemaJourney({
	venue,
	hold,
}: {
	venue: string;
	hold: Hold;
}) {
	const [quote, setQuote] = useState(""),
		[busy, setBusy] = useState(false),
		[error, setError] = useState("");
	const pending = useRef<string | undefined>(undefined);
	async function issue() {
		setBusy(true);
		setError("");
		try {
			const current = operationalQuoteHold(hold, venue);
			if (!current) throw Error("Current package hold required");
			pending.current ??= operationalQuoteBody(
				current,
				crypto.randomUUID(),
				"BANK",
			);
			const result = await issueOperationalQuote(pending.current);
			setQuote(result.quoteId);
		} catch (e) {
			setError(notice(e));
		} finally {
			setBusy(false);
		}
	}
	return (
		<Card title="Booking quotation">
			<p>
				The current package and reserved interval determine the quotation.
				Review and accept its exact terms before requesting payment. A hold is
				not a confirmed booking.
			</p>
			<Button
				disabled={busy || hold.state !== "ACTIVE"}
				onClick={() => void issue()}
			>
				{pending.current
					? "Retry same quotation request"
					: "Create booking quotation"}
			</Button>
			{error && <p role="alert">{error}</p>}
			{quote && (
				<TrustedBankWorkflow
					key={quote}
					initialVenue={venue}
					initialQuote={quote}
				/>
			)}
		</Card>
	);
}
export function CustomerCinemaBookings({ bookingId }: { bookingId?: string }) {
	const [items, setItems] = useState<ReturnType<typeof cinemaBooking>[]>([]),
		[guests, setGuests] = useState<Roster | null>(null),
		[label, setLabel] = useState(""),
		[error, setError] = useState(""),
		[busy, setBusy] = useState(false);
	const pending = useRef<{
		path: string;
		body: Record<string, unknown>;
	} | null>(null);
	const load = useCallback(async () => {
		setBusy(true);
		setError("");
		try {
			if (bookingId) {
				const b = cinemaBooking(
					await roomRequest(`/api/bookings/${bookingId}`),
				);
				setItems([b]);
				setGuests(
					roster(
						await roomRequest(`/api/bookings/${bookingId}/guest-roster`),
						bookingId,
					),
				);
			} else {
				const raw = await roomRequest<{ items: unknown[] }>(`/api/bookings`);
				setItems(raw.items.map(cinemaBooking));
			}
		} catch (e) {
			setItems([]);
			setGuests(null);
			setError(notice(e));
		} finally {
			setBusy(false);
		}
	}, [bookingId]);
	useEffect(() => {
		void load();
		const clear = () => {
			setItems([]);
			setGuests(null);
		};
		window.addEventListener("cinenest-session-change", clear);
		window.addEventListener("pagehide", clear);
		return () => {
			window.removeEventListener("cinenest-session-change", clear);
			window.removeEventListener("pagehide", clear);
		};
	}, [load]);
	async function command(add: boolean) {
		if (!guests || !bookingId) return;
		setBusy(true);
		setError("");
		try {
			pending.current ??= {
				path: `/api/bookings/${bookingId}/guest-roster${add ? "/companions" : ""}`,
				body: {
					commandKey: crypto.randomUUID(),
					bookingRevision: guests.bookingRevision,
					revision: guests.revision,
					...(add ? { label } : {}),
				},
			};
			setGuests(
				roster(
					await roomRequest(pending.current.path, {
						method: "POST",
						body: JSON.stringify(pending.current.body),
					}),
					bookingId,
				),
			);
			pending.current = null;
			setLabel("");
		} catch (e) {
			setError(notice(e));
			if (e instanceof RoomRequestError && [401, 403, 404].includes(e.status)) {
				setItems([]);
				setGuests(null);
			}
		} finally {
			setBusy(false);
		}
	}
	return (
		<section aria-label="Confirmed cinema bookings">
			<h1>Your cinema bookings</h1>
			<Button disabled={busy} onClick={() => void load()}>
				Refresh bookings
			</Button>
			{error && <p role="alert">{error}</p>}
			{!busy && !error && !items.length && (
				<p>
					No confirmed bookings.{" "}
					<Link href="/rooms">Choose a room and package</Link>.
				</p>
			)}
			{items.map((b) => (
				<Card key={b.id} title={b.purchase.packageName}>
					{b.qualificationOnly && (
						<p>SYNTHETIC_TEST_ONLY — no real banking or admission.</p>
					)}
					<p>Booking confirmed · {b.id}</p>
					<p>
						{b.purchase.sessionStart} – {b.purchase.sessionEnd} (
						{b.purchase.timezone})
					</p>
					<p>
						{bankAmount(b.purchase.amountMinor, b.purchase.currency)} ·{" "}
						{b.purchase.guests} guests
					</p>
					<p>
						Physical readiness: UNVERIFIED. Confirmation is separate from guest
						eligibility and staff admission.
					</p>
					{!bookingId && (
						<Link href={`/bookings/${b.id}`}>Manage guests and booking</Link>
					)}
				</Card>
			))}
			{guests && (
				<Card title="Guest roster">
					<ul>
						{guests.entries.map((g) => (
							<li key={g.id}>{g.label} · eligibility unverified</li>
						))}
					</ul>
					<p>Remaining purchased places: {guests.remaining}</p>
					{guests.permittedActions.includes("INITIALIZE") && (
						<Button disabled={busy} onClick={() => void command(false)}>
							Register booker
						</Button>
					)}
					{guests.permittedActions.includes("ADD") && (
						<>
							<label>
								Companion label
								<input
									placeholder="SYNTHETIC-1"
									value={label}
									maxLength={80}
									onChange={(e) => setLabel(e.target.value)}
								/>
							</label>
							<Button
								disabled={busy || !label.trim()}
								onClick={() => void command(true)}
							>
								Add companion
							</Button>
						</>
					)}
					{pending.current && (
						<Button
							disabled={busy}
							onClick={() =>
								void command(!!pending.current?.path.endsWith("/companions"))
							}
						>
							Retry same roster command
						</Button>
					)}
				</Card>
			)}
		</section>
	);
}

type Session = {
	bookingRevision: number;
	rosterRevision: number | null;
	roomId: string;
	startAvailable: boolean;
	checkoutAvailable: boolean;
	checkIn: { actorId: string; commandKey: string } | null;
	events: { eventId: string; eventType: string }[];
};
type Case = {
	case_id: string;
	revision: number;
	state: string;
	assignee_id: string | null;
	checklist: string[];
	physicalReadiness: string;
	permittedActions: string[];
};
export function CinemaGuestSelector({
	booking,
	entries,
	value,
	onChange,
}: {
	booking: string;
	entries: Roster["entries"];
	value: string;
	onChange: (value: string) => void;
}) {
	return (
		<SelectField
			id={`cinema-guest-${booking}`}
			label="Guest"
			value={value}
			onChange={(event) => onChange(event.target.value)}
		>
			<option value="">Select guest</option>
			{entries.map((guest) => (
				<option key={guest.id} value={guest.id}>
					{guest.label}
				</option>
			))}
		</SelectField>
	);
}
export function StaffCinemaBooking({ booking }: { booking: StaffBooking }) {
	const venue = booking.venueId,
		id = booking.bookingId;
	const [guests, setGuests] = useState<Roster | null>(null),
		[session, setSession] = useState<Session | null>(null),
		[assessment, setAssessment] = useState(""),
		[check, setCheck] = useState<{
			available: boolean;
			rosterRevision: number | null;
		} | null>(null),
		[handoff, setHandoff] = useState<Case | null>(null),
		[error, setError] = useState(""),
		[source, setSource] = useState(""),
		[selected, setSelected] = useState(""),
		[assignee, setAssignee] = useState(""),
		[busy, setBusy] = useState(false);
	const pending = useRef<{
		path: string;
		body: Record<string, unknown>;
	} | null>(null);
	const call = useCallback(
		(path: string, body?: Record<string, unknown>) =>
			cinemaStaffCall(venue, id, path, body),
		[venue, id],
	);
	const load = useCallback(async () => {
		setBusy(true);
		setError("");
		const reads = await Promise.allSettled([
			call(cinemaPath(venue, id, "guest-roster")),
			call(cinemaPath(venue, id, "guest-admission")),
			call(cinemaPath(venue, id, "guest-check-in")),
			call(cinemaPath(venue, id, "session")),
		]);
		if (reads[0].status === "fulfilled") setGuests(roster(reads[0].value, id));
		else setGuests(null);
		if (reads[1].status === "fulfilled")
			setAssessment(String(reads[1].value.status));
		else setAssessment("Unavailable to this authority");
		if (reads[2].status === "fulfilled") setCheck(reads[2].value);
		else setCheck(null);
		if (reads[3].status === "fulfilled") setSession(reads[3].value);
		else setSession(null);
		if (reads.every((r) => r.status === "rejected"))
			setError("Scoped workflow unavailable. No authority is inferred.");
		setBusy(false);
	}, [call, venue, id]);
	useEffect(() => {
		void load();
		const clear = () => {
			setGuests(null);
			setSession(null);
			setCheck(null);
			setHandoff(null);
		};
		window.addEventListener("cinenest-session-change", clear);
		return () => window.removeEventListener("cinenest-session-change", clear);
	}, [load]);
	async function command(path: string, body: Record<string, unknown>) {
		if (
			pending.current &&
			(pending.current.path !== path ||
				JSON.stringify(pending.current.body) !== JSON.stringify(body))
		) {
			setError(
				"Previous command is unresolved. Retry its original command or reconcile history first.",
			);
			return;
		}
		setBusy(true);
		setError("");
		try {
			pending.current ??= { path, body };
			const response = await call(pending.current.path, pending.current.body);
			pending.current = null;
			if (response.case) setHandoff(response.case);
			else if (response.case_id) setHandoff(response);
			await load();
		} catch (e) {
			setError(notice(e));
			if (e instanceof RoomRequestError && [401, 403].includes(e.status)) {
				setGuests(null);
				setSession(null);
				setHandoff(null);
			}
		} finally {
			setBusy(false);
		}
	}
	function sessionBody() {
		if (!session?.checkIn) throw Error("Current check-in required");
		return {
			commandKey: crypto.randomUUID(),
			bookingRevision: session.bookingRevision,
			rosterRevision: session.rosterRevision,
			checkInActorId: session.checkIn.actorId,
			checkInCommandKey: session.checkIn.commandKey,
		};
	}
	return (
		<section aria-label="Cinema staff lifecycle">
			<h2>Confirmed booking lifecycle</h2>
			<p>
				The same funded booking continues through scoped guest review, check-in,
				session and cleaning. No action certifies physical safety.
			</p>
			<Button disabled={busy} onClick={() => void load()}>
				Refresh cinema workflow
			</Button>
			{error && <p role="alert">{error}</p>}
			{pending.current && (
				<Button
					disabled={busy}
					onClick={() => {
						const retry = pending.current;
						if (retry) void command(retry.path, retry.body);
					}}
				>
					Retry same staff command
				</Button>
			)}
			{guests && (
				<Card title="Guest eligibility">
					<p>{assessment}</p>
					<ul>
						{guests.entries.map((g) => (
							<li key={g.id}>{g.label}</li>
						))}
					</ul>
					<CinemaGuestSelector
						booking={id}
						entries={guests.entries}
						value={selected}
						onChange={setSelected}
					/>
					<label>
						Protected evidence reference
						<input
							value={source}
							maxLength={128}
							onChange={(e) => setSource(e.target.value)}
						/>
					</label>
					{["ELIGIBLE", "DENIED", "REVOKED"].map((outcome) => (
						<Button
							key={outcome}
							disabled={busy || !selected || !source}
							onClick={() =>
								void command(cinemaPath(venue, id, "guest-decisions"), {
									commandKey: crypto.randomUUID(),
									guestId: selected,
									bookingRevision: guests.bookingRevision,
									rosterRevision: guests.revision,
									sourceReference: source,
									outcome,
								})
							}
						>
							{outcome === "ELIGIBLE"
								? "Record eligible review"
								: outcome === "DENIED"
									? "Record denial"
									: "Revoke eligibility"}
						</Button>
					))}
				</Card>
			)}
			{check && (
				<Button
					disabled={busy || !check.available || !guests}
					onClick={() =>
						void command(cinemaPath(venue, id, "guest-check-in"), {
							commandKey: crypto.randomUUID(),
							roomId: booking.roomId,
							bookingRevision: booking.revision,
							rosterRevision: check.rosterRevision,
						})
					}
				>
					Record staff check-in
				</Button>
			)}
			{session && (
				<Card title="Session">
					<ul>
						{session.events.map((e) => (
							<li key={e.eventId}>{e.eventType}</li>
						))}
					</ul>
					<Button
						disabled={busy || !session.startAvailable}
						onClick={() =>
							void command(
								cinemaPath(venue, id, "session/starts"),
								sessionBody(),
							)
						}
					>
						Record START
					</Button>
					<Button
						disabled={busy || !session.checkoutAvailable}
						onClick={() =>
							void command(cinemaPath(venue, id, "session/checkouts"), {
								...sessionBody(),
								startEventId: session.events.find(
									(e) => e.eventType === "START",
								)?.eventId,
							})
						}
					>
						Record CHECKOUT
					</Button>
					{session.events.some((e) => e.eventType === "CHECKOUT") && (
						<Button
							disabled={busy}
							onClick={() =>
								void command(
									cinemaPath(venue, id, "session/cleaning-handoff"),
									{
										checkoutEventId: session.events.find(
											(e) => e.eventType === "CHECKOUT",
										)?.eventId,
									},
								)
							}
						>
							Record or recover cleaning handoff
						</Button>
					)}
					<p>Physical occupancy UNKNOWN; physical readiness UNVERIFIED.</p>
				</Card>
			)}
			{handoff && (
				<Card title={`Cleaning · ${handoff.state}`}>
					<p>
						Case {handoff.case_id}. Independent review records an assertion, not
						physical certification.
					</p>
					<label>
						Assigned cleaner reference
						<input
							value={assignee}
							onChange={(e) => setAssignee(e.target.value)}
						/>
					</label>
					<Button
						disabled={busy || !cinemaId.test(assignee)}
						onClick={() =>
							void command(
								`/api/admin/venues/${venue}/operations/cases/${handoff.case_id}/assignments`,
								{
									commandKey: crypto.randomUUID(),
									expectedVersion: handoff.revision,
									assigneeId: assignee,
								},
							)
						}
					>
						Assign cleaner
					</Button>
					{[
						["acknowledgements", "Acknowledge cleaning"],
						["completion-assertions", "Assert cleaning complete"],
						["reviews", "Independent cleaning review"],
					].map(([action, label]) => (
						<Button
							key={action}
							disabled={busy}
							onClick={() =>
								void command(
									`/api/admin/venues/${venue}/operations/cases/${handoff.case_id}/${action}`,
									{
										commandKey: crypto.randomUUID(),
										expectedVersion: handoff.revision,
									},
								)
							}
						>
							{label}
						</Button>
					))}
					{handoff.checklist.map((item) => (
						<Button
							key={item}
							disabled={busy}
							onClick={() =>
								void command(
									`/api/admin/venues/${venue}/operations/cases/${handoff.case_id}/checklist`,
									{
										commandKey: crypto.randomUUID(),
										expectedVersion: handoff.revision,
										item,
										asserted: true,
									},
								)
							}
						>
							Assert {item}
						</Button>
					))}
				</Card>
			)}
		</section>
	);
}
