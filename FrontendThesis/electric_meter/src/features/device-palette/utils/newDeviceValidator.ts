import { z } from "zod";

const extraParamEntrySchema = z.object({
	name: z.string(),
	value: z.string(),
});

export const newDeviceFormSchema = z
	.object({
		name: z.string().min(2).max(50),
		description: z.string().min(2).max(50),
		consumption_value: z.number().min(0).max(500, { message: "Base consumption cannot exceed 50 kW" }),
		is_default: z.boolean(),
		peak_consumption: z.number().min(0).max(5000, { message: "Peak consumption cannot exceed 100 kW" }),
		cycle_duration: z.number().min(0).max(86400, { message: "Cycle duration cannot exceed 24 hours (86400 seconds)" }),
		on_duration: z.number().min(0).max(86400, { message: "On duration cannot exceed 24 hours (86400 seconds)" }),
		algorithm_id: z.string().min(1, { message: "Algorithm is required" }),
		/** UI flag; API receives `extra_params` as an object built from `extra_params_entries`. */
		extra_params_enabled: z.boolean(),
		extra_params_entries: z.array(extraParamEntrySchema).min(1),
	})
	.superRefine((data, ctx) => {
		if (!data.extra_params_enabled) return;

		const usedKeys = new Set<string>();
		for (let i = 0; i < data.extra_params_entries.length; i++) {
			const row = data.extra_params_entries[i];
			const key = row.name.trim();
			const hasValue = row.value.trim() !== "";
			if (!key && hasValue) {
				ctx.addIssue({
					code: z.ZodIssueCode.custom,
					message: "Name is required when a value is set",
					path: ["extra_params_entries", i, "name"],
				});
			}
			if (!key) continue;
			if (usedKeys.has(key)) {
				ctx.addIssue({
					code: z.ZodIssueCode.custom,
					message: "Duplicate parameter name",
					path: ["extra_params_entries", i, "name"],
				});
			}
			usedKeys.add(key);
		}
	});

export type ExtraParamEntry = z.infer<typeof extraParamEntrySchema>;

export type NewDeviceFormValues = z.infer<typeof newDeviceFormSchema>;

/** Maps form rows to the API `extra_params` object (empty when disabled). */
export function buildExtraParamsFromForm(
	enabled: boolean,
	entries: ExtraParamEntry[],
): Record<string, string | number | boolean> {
	if (!enabled) return {};
	const out: Record<string, string | number | boolean> = {};
	for (const e of entries) {
		const k = e.name.trim();
		if (!k) continue;
		out[k] = e.value;
	}
	return out;
}
