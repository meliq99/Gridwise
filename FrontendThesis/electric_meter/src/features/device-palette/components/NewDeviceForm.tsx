import type { UseFormReturn } from "react-hook-form";
import type { NewDeviceFormValues } from "../utils/newDeviceValidator";
import { useFieldArray } from "react-hook-form";
import {
	FormControl,
	FormField,
	FormItem,
	FormLabel,
	FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { useSimulationConfig } from "@/hooks/queries";
import {
	Select,
	SelectContent,
	SelectItem,
	SelectTrigger,
	SelectValue,
} from "@/components/ui/select";
import { Info, Plus, Trash2 } from "lucide-react";

const NewDeviceForm = ({
	form,
}: {
	form: UseFormReturn<NewDeviceFormValues>;
}) => {
	const { data: simulationConfig } = useSimulationConfig();
	const extraParamsEnabled = form.watch("extra_params_enabled");

	const { fields, append, remove } = useFieldArray({
		control: form.control,
		name: "extra_params_entries",
	});

	const algorithms = simulationConfig?.consumption_algorithms;

	return (
		<div className="space-y-4 py-4">
			<FormField
				control={form.control}
				name="name"
				render={({ field }) => (
					<FormItem>
						<FormLabel>Name</FormLabel>
						<FormControl>
							<Input {...field} />
						</FormControl>
						<FormMessage />
					</FormItem>
				)}
			/>
			<FormField
				control={form.control}
				name="description"
				render={({ field }) => (
					<FormItem>
						<FormLabel>Description</FormLabel>
						<FormControl>
							<Input {...field} />
						</FormControl>
						<FormMessage />
					</FormItem>
				)}
			/>
			<div className="grid grid-cols-2 gap-4">
				<FormField
					control={form.control}
					name="consumption_value"
					render={({ field }) => (
						<FormItem>
							<FormLabel>Base Consumption (W)</FormLabel>
							<FormControl>
								<Input 
									{...field} 
									type="number" 
									step="1"
									placeholder="e.g., 2.5"
									onChange={e => field.onChange(Number.parseFloat(e.target.value) || 0)}
								/>
							</FormControl>
							<FormMessage />
						</FormItem>
					)}
				/>
				<FormField
					control={form.control}
					name="peak_consumption"
					render={({ field }) => (
						<FormItem>
							<FormLabel>Peak Consumption (W)</FormLabel>
							<FormControl>
								<Input 
									{...field} 
									type="number" 
									step="1"
									placeholder="e.g., 5.0"
									onChange={e => field.onChange(Number.parseFloat(e.target.value) || 0)}
								/>
							</FormControl>
							<FormMessage />
						</FormItem>
					)}
				/>
			</div>
			<div className="grid grid-cols-2 gap-4">
				<FormField
					control={form.control}
					name="cycle_duration"
					render={({ field }) => (
						<FormItem>
							<FormLabel>Cycle Duration (s)</FormLabel>
							<FormControl>
								<Input 
									{...field} 
									type="number" 
									step="1"
									placeholder="e.g., 3600"
									onChange={e => field.onChange(Number.parseFloat(e.target.value) || 0)}
								/>
							</FormControl>
							<FormMessage />
						</FormItem>
					)}
				/>
				<FormField
					control={form.control}
					name="on_duration"
					render={({ field }) => (
						<FormItem>
							<FormLabel>On Duration (s)</FormLabel>
							<FormControl>
								<Input 
									{...field} 
									type="number" 
									step="1"
									placeholder="e.g., 1800"
									onChange={e => field.onChange(Number.parseFloat(e.target.value) || 0)}
								/>
							</FormControl>
							<FormMessage />
						</FormItem>
					)}
				/>
			</div>
			<FormField
				control={form.control}
				name="algorithm_id"
				render={({ field }) => (
					<FormItem>
						<FormLabel>Algorithm</FormLabel>
						<Select onValueChange={field.onChange} defaultValue={field.value}>
							<FormControl>
								<SelectTrigger>
									<SelectValue placeholder="Select an algorithm" />
								</SelectTrigger>
							</FormControl>
							<SelectContent>
								{algorithms?.map((algorithm) => (
									<SelectItem key={algorithm.id} value={algorithm.id}>
										{algorithm.name}
									</SelectItem>
								))}
							</SelectContent>
						</Select>
						<FormMessage />
					</FormItem>
				)}
			/>
			<FormField
				control={form.control}
				name="extra_params_enabled"
				render={({ field }) => (
					<FormItem className="flex flex-row items-start gap-3 rounded-md border border-border p-3 shadow-xs">
						<FormControl>
							<input
								type="checkbox"
								className="mt-1 h-4 w-4 shrink-0 rounded border-input accent-indigo-600"
								checked={field.value}
								onChange={(e) => field.onChange(e.target.checked)}
							/>
						</FormControl>
						<div className="min-w-0 flex-1 space-y-1">
							<FormLabel className="font-medium leading-none">Extra params</FormLabel>
							<p className="text-muted-foreground text-sm">
								Send additional parameters to the algorithm as a key–value object.
							</p>
						</div>
					</FormItem>
				)}
			/>
			{extraParamsEnabled && (
				<div className="space-y-3 rounded-md border border-dashed border-indigo-200 bg-indigo-50/40 p-3">
					<div className="text-sm font-medium text-indigo-900">Algorithm parameters</div>
					{fields.map((fieldRow, index) => (
						<div key={fieldRow.id} className="flex gap-2">
							<div className="grid flex-1 grid-cols-2 gap-2">
								<FormField
									control={form.control}
									name={`extra_params_entries.${index}.name`}
									render={({ field }) => (
										<FormItem>
											<div className="flex items-center gap-1.5">
												<FormLabel>Name</FormLabel>
												<span
													title="This name is the one defined in the algorithm."
													className="inline-flex cursor-help text-muted-foreground"
												>
													<Info className="h-3.5 w-3.5" aria-hidden />
												</span>
											</div>
											<FormControl>
												<Input {...field} placeholder="parameter_name" autoComplete="off" />
											</FormControl>
											<FormMessage />
										</FormItem>
									)}
								/>
								<FormField
									control={form.control}
									name={`extra_params_entries.${index}.value`}
									render={({ field }) => (
										<FormItem>
											<FormLabel>Value</FormLabel>
											<FormControl>
												<Input {...field} placeholder="value" autoComplete="off" />
											</FormControl>
											<FormMessage />
										</FormItem>
									)}
								/>
							</div>
							{fields.length > 1 && (
								<Button
									type="button"
									variant="ghost"
									size="icon"
									className="mt-7 h-9 w-9 shrink-0 text-muted-foreground hover:text-destructive"
									onClick={() => remove(index)}
									aria-label="Remove parameter row"
								>
									<Trash2 className="h-4 w-4" />
								</Button>
							)}
						</div>
					))}
					<Button
						type="button"
						variant="outline"
						size="sm"
						className="w-full gap-1 border-indigo-200 text-indigo-700 hover:bg-indigo-50"
						onClick={() => append({ name: "", value: "" })}
					>
						<Plus className="h-4 w-4" />
						Add parameter
					</Button>
				</div>
			)}
		</div>
	);
};

export default NewDeviceForm;
