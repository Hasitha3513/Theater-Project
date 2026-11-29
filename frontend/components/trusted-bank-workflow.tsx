"use client";
import { useState } from "react";
import {
	bankReference,
	bankAmount,
	trustedBankCall,
	validateTrustedBank,
	type TrustedBankRequest,
} from "../lib/trusted-bank";
export function TrustedBankWorkflow({
	staff = false,
	initialVenue = "",
	initialQuote = "",
}: {
	staff?: boolean;
	initialVenue?: string;
	initialQuote?: string;
}) {
	const [venue, setVenue] = useState(initialVenue),
		[terms, setTerms] = useState(initialQuote),
		[reference, setReference] = useState(""),
		[credit, setCredit] = useState(""),
		[movement, setMovement] = useState(""),
		[refund, setRefund] = useState(""),
		[amount, setAmount] = useState(""),
		[paid, setPaid] = useState(""),
		[image, setImage] = useState<File | null>(null),
		[detail, setDetail] = useState<TrustedBankRequest | null>(null),
		[list, setList] = useState<TrustedBankRequest[]>([]),
		[finance, setFinance] = useState(""),
		[message, setMessage] = useState(""),
		[busy, setBusy] = useState(false);
	// Keep the exact key after an uncertain result. Refresh before starting a distinct operation.
	const [pending, setPending] = useState<{
		path: string;
		body: Record<string, unknown>;
	} | null>(null);
	const [offer, setOffer] = useState<Record<string, unknown> | null>(null),
		[accepted, setAccepted] = useState(false);
	const root = `/api/admin/venues/${venue}/bank/trusted`;
	async function load() {
		setBusy(true);
		setMessage("");
		try {
			const base = staff ? `${root}/requests` : "/api/bank/trusted/requests";
			const value = await trustedBankCall(
				reference ? `${base}/${reference}` : base,
			);
			if (reference) setDetail(validateTrustedBank(value));
			else {
				if (!Array.isArray(value) || value.length > 100) throw new Error();
				setList(value.map(validateTrustedBank));
			}
			if (staff)
				setFinance(
					JSON.stringify(await trustedBankCall(`${root}/finance`), null, 2),
				);
			setPending(null);
		} catch {
			setMessage(
				"Bank workflow unavailable or access denied. Approved bank configuration is required.",
			);
		} finally {
			setBusy(false);
		}
	}
	async function send(path: string, body: Record<string, unknown>) {
		const command = pending ?? {
			path,
			body: { ...body, commandKey: crypto.randomUUID() },
		};
		if (
			pending &&
			(pending.path !== path ||
				Object.keys(body).some((k) => body[k] !== pending.body[k]))
		) {
			setMessage(
				"A prior outcome is uncertain. Refresh or retry the original command before changing it.",
			);
			return;
		}
		setBusy(true);
		setPending(command);
		setMessage("");
		try {
			const value = await trustedBankCall(command.path, command.body);
			if (
				value &&
				typeof value === "object" &&
				"requestId" in value &&
				"claimStatus" in value
			) {
				const row = validateTrustedBank(value);
				setDetail(row);
				setReference(row.requestId);
			}
			if (value && typeof value === "object") {
				if ("creditId" in value && typeof value.creditId === "string")
					setCredit(value.creditId);
				if ("refundId" in value && typeof value.refundId === "string")
					setRefund(value.refundId);
			}
			setMessage(
				"Recorded. Review the actual state; no bank payout or physical readiness is implied.",
			);
			setPending(null);
		} catch {
			setMessage(
				"Outcome not confirmed. Keep this command for retry, or refresh history before proceeding.",
			);
		} finally {
			setBusy(false);
		}
	}
	async function submitClaim() {
		if (
			!detail ||
			!image ||
			image.size > 5 * 1024 * 1024 ||
			!["image/png", "image/jpeg"].includes(image.type) ||
			!paid
		)
			return;
		const bytes = new Uint8Array(await image.arrayBuffer());
		let binary = "";
		for (const byte of bytes) binary += String.fromCharCode(byte);
		await send(`/api/bank/trusted/requests/${detail.requestId}/claims`, {
			expectedRevision: detail.revision,
			amountMinor: amount,
			paidAt: new Date(paid).toISOString(),
			mime: image.type,
			receiptBase64: btoa(binary),
		});
	}
	const validVenue = bankReference.test(venue),
		validRequest = bankReference.test(reference),
		validCredit = bankReference.test(credit),
		validAmount = /^[1-9][0-9]{0,17}$/.test(amount);
	return (
		<section aria-labelledby="trusted-bank-heading" className="panel">
			<h2 id="trusted-bank-heading">Manual bank workflow</h2>
			<p>
				Receipt submitted → independent bank-credit review → allocation →
				guarded booking confirmation. Each state is separate. Physical readiness
				remains unverified.
			</p>
			<p>
				Unavailable until approved receiving-account, evidence-source and
				Finance controls are configured.
			</p>
			<label>
				Venue reference
				<input value={venue} onChange={(e) => setVenue(e.target.value)} />
			</label>
			<label>
				Request reference
				<input
					value={reference}
					onChange={(e) => setReference(e.target.value)}
				/>
			</label>
			<button
				type="button"
				disabled={
					busy || (staff && !validVenue) || (!!reference && !validRequest)
				}
				onClick={() => void load()}
			>
				Refresh bank status
			</button>
			{!staff && (
				<>
					<label>
						Issued quotation / terms reference
						<input value={terms} onChange={(e) => setTerms(e.target.value)} />
					</label>
					<button
						type="button"
						disabled={busy || !validVenue || !bankReference.test(terms)}
						onClick={() => {
							setBusy(true);
							setAccepted(false);
							void trustedBankCall(
								`/api/bank/trusted/venues/${venue}/quotes/${terms}`,
							)
								.then((value) => {
									if (
										!value ||
										typeof value !== "object" ||
										!("termsId" in value) ||
										value.termsId !== terms
									)
										throw new Error();
									setOffer(value as Record<string, unknown>);
								})
								.catch(() => {
									setOffer(null);
									setMessage("Current issued quotation unavailable.");
								})
								.finally(() => setBusy(false));
						}}
					>
						Review current quotation
					</button>
					{offer && (
						<div>
							<section aria-label="Quoted package and commercial terms">
								<pre>{JSON.stringify(offer.snapshot, null, 2)}</pre>
							</section>
							<label>
								<input
									type="checkbox"
									checked={accepted}
									onChange={(e) => setAccepted(e.target.checked)}
								/>
								I accept the displayed quotation and commercial terms
							</label>
						</div>
					)}
					<button
						type="button"
						disabled={
							busy ||
							!validVenue ||
							!bankReference.test(terms) ||
							!offer ||
							offer.termsId !== terms ||
							!accepted
						}
						onClick={() =>
							void send(`/api/bank/trusted/venues/${venue}/requests`, {
								termsId: terms,
								acceptTerms: true,
							})
						}
					>
						Create bank request
					</button>
				</>
			)}
			{list.map((r) => (
				<button
					type="button"
					key={r.requestId}
					onClick={() => {
						setReference(r.requestId);
						setDetail(r);
					}}
				>
					{r.requestId} · {r.allocationStatus}
				</button>
			))}
			{detail && (
				<div>
					<h3>Request status</h3>
					{detail.qualificationOnly && (
						<strong>SYNTHETIC_TEST_ONLY — no real funds verified</strong>
					)}
					<p>
						{bankAmount(detail.amountMinor, detail.currency)} ·{" "}
						{detail.claimStatus} · {detail.allocationStatus} · Booking:{" "}
						{detail.bookingStatus}
					</p>
					<p>
						Outstanding: {bankAmount(detail.outstandingMinor, detail.currency)}
					</p>
					<p>{detail.instructions}</p>
					<p>Physical readiness: {detail.physicalReadiness}</p>
				</div>
			)}
			<label>
				Amount in minor units
				<input
					inputMode="numeric"
					value={amount}
					onChange={(e) => setAmount(e.target.value)}
				/>
			</label>
			{!staff && detail && (
				<>
					<label>
						Declared payment time
						<input
							type="datetime-local"
							value={paid}
							onChange={(e) => setPaid(e.target.value)}
						/>
					</label>
					<label>
						Private receipt (PNG/JPEG, maximum 5 MiB)
						<input
							type="file"
							accept="image/png,image/jpeg"
							onChange={(e) => setImage(e.target.files?.[0] ?? null)}
						/>
					</label>
					<button
						type="button"
						disabled={busy || !validAmount || !paid || !image}
						onClick={() => void submitClaim()}
					>
						Submit claim — not verified bank credit
					</button>
				</>
			)}
			{staff && (
				<>
					<label>
						Protected bank movement reference
						<input
							value={movement}
							onChange={(e) => setMovement(e.target.value)}
						/>
					</label>
					<button
						type="button"
						disabled={busy || !validVenue || !bankReference.test(movement)}
						onClick={() =>
							void send(`${root}/credits`, { movementId: movement })
						}
					>
						Retrieve protected bank-side credit
					</button>
					<label>
						Credit reference
						<input value={credit} onChange={(e) => setCredit(e.target.value)} />
					</label>
					<button
						type="button"
						disabled={
							busy || !validVenue || !validRequest || !validCredit || !detail
						}
						onClick={() =>
							void send(`${root}/requests/${reference}/reviews`, {
								creditId: credit,
								expectedRevision: detail?.revision,
							})
						}
					>
						Record independent credit review
					</button>
					<button
						type="button"
						disabled={
							busy ||
							!validVenue ||
							!validRequest ||
							!validCredit ||
							!validAmount ||
							!detail
						}
						onClick={() =>
							void send(`${root}/requests/${reference}/allocations`, {
								creditId: credit,
								amountMinor: amount,
								expectedRevision: detail?.revision,
							})
						}
					>
						Allocate reviewed credit
					</button>
					<button
						type="button"
						disabled={busy || !validVenue || !validCredit}
						onClick={() =>
							void send(`${root}/credits/${credit}/events`, {
								kind: "DISPUTED",
							})
						}
					>
						Record dispute
					</button>
					<button
						type="button"
						disabled={busy || !validVenue || !validCredit}
						onClick={() =>
							void send(`${root}/credits/${credit}/events`, {
								kind: "REVERSED",
							})
						}
					>
						Record bank reversal
					</button>
					<button
						type="button"
						disabled={busy || !validVenue || !validCredit || !validAmount}
						onClick={() =>
							void send(`${root}/credits/${credit}/refunds`, {
								amountMinor: amount,
							})
						}
					>
						Reserve unallocated refund — no payout
					</button>
					<label>
						Refund reference
						<input value={refund} onChange={(e) => setRefund(e.target.value)} />
					</label>
					<button
						type="button"
						disabled={busy || !validVenue || !bankReference.test(refund)}
						onClick={() => void send(`${root}/refunds/${refund}/reviews`, {})}
					>
						Independently review refund — no payout
					</button>
					<section aria-label="Financial reconciliation">
						<pre>{finance}</pre>
					</section>
				</>
			)}
			{pending && (
				<p role="status">
					An unconfirmed command is retained in this page. Do not change its
					payload or assume a financial result.
				</p>
			)}
			<p role="status">{message}</p>
		</section>
	);
}
