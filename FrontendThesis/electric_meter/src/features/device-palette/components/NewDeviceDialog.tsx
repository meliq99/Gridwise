import { Button } from "@/components/ui/button";
import { Dialog, DialogContent, DialogTrigger } from "@/components/ui/dialog";
import CreateNewDeviceHeader from "./NewDeviceHeader";
import CreateNewDeviceFooter from "./NewDeviceFooter";
import { Plus } from "lucide-react";
import NewDeviceForm from "./NewDeviceForm";
import { useForm } from "react-hook-form";
import {
	buildExtraParamsFromForm,
	newDeviceFormSchema,
	type NewDeviceFormValues,
} from "../utils/newDeviceValidator";
import { zodResolver } from "@hookform/resolvers/zod";
import { Form } from "@/components/ui/form";
import { useCreateDevice, useUpdateDevice } from "../hooks/mutations";
import { useState, useEffect, useCallback } from "react";
import type { Device } from "@/types/device";

interface NewDeviceDialogProps {
	isEditMode?: boolean;
	editDevice?: Device | null;
	isOpen?: boolean;
	onOpenChange?: (open: boolean) => void;
	trigger?: React.ReactNode;
	onUpdateSuccess?: () => void;
}

export const NewDeviceDialog = ({
	isEditMode = false,
	editDevice = null,
	isOpen: controlledIsOpen,
	onOpenChange: controlledOnOpenChange,
	trigger,
	onUpdateSuccess,
}: NewDeviceDialogProps) => {
	const [internalIsOpen, setInternalIsOpen] = useState(false);
	const { mutate: createDevice } = useCreateDevice();
	const { mutate: updateDevice } = useUpdateDevice();

	// Use controlled or internal state
	const isOpen = controlledIsOpen !== undefined ? controlledIsOpen : internalIsOpen;
	const setIsOpen = controlledOnOpenChange || setInternalIsOpen;

	const getDefaultValues = useCallback(() => {
		const emptyExtra = {
			extra_params_enabled: false,
			extra_params_entries: [{ name: "", value: "" }],
		};

		if (isEditMode && editDevice) {
			const ep = editDevice.extra_params;
			const hasExtra =
				ep &&
				typeof ep === "object" &&
				!Array.isArray(ep) &&
				Object.keys(ep).length > 0;

			return {
				name: editDevice.name,
				description: editDevice.description,
				consumption_value: editDevice.consumption_value,
				peak_consumption: editDevice.peak_consumption,
				cycle_duration: editDevice.cycle_duration,
				on_duration: editDevice.on_duration,
				algorithm_id: editDevice.algorithm_id,
				is_default: editDevice.is_default,
				...(hasExtra
					? {
							extra_params_enabled: true,
							extra_params_entries: Object.entries(ep).map(([name, value]) => ({
								name,
								value:
									value === null || value === undefined
										? ""
										: typeof value === "object"
											? JSON.stringify(value)
											: String(value),
							})),
						}
					: emptyExtra),
			};
		}
		return {
			name: "",
			description: "",
			consumption_value: 0,
			peak_consumption: 0,
			cycle_duration: 0,
			on_duration: 0,
			algorithm_id: "",
			is_default: false,
			...emptyExtra,
		};
	}, [isEditMode, editDevice]);

	const newDeviceForm = useForm<NewDeviceFormValues>({
		resolver: zodResolver(newDeviceFormSchema),
		defaultValues: getDefaultValues(),
	});

	// Reset form when editDevice changes
	useEffect(() => {
		newDeviceForm.reset(getDefaultValues());
	}, [getDefaultValues, newDeviceForm]);

	const onSubmit = (values: NewDeviceFormValues) => {
		const {
			extra_params_enabled,
			extra_params_entries,
			...rest
		} = values;
		const apiPayload = {
			...rest,
			extra_params: buildExtraParamsFromForm(extra_params_enabled, extra_params_entries),
		};

		if (isEditMode && editDevice) {
			// Update existing device
			updateDevice(
				{ ...apiPayload, id: editDevice.id },
				{
					onSuccess: () => {
						// Reset form and close dialog on success
						newDeviceForm.reset();
						setIsOpen(false);
						// Call the success callback if provided
						onUpdateSuccess?.();
					},
					onError: (error) => {
						// Keep dialog open on error
						console.error("Failed to update device:", error);
					},
				}
			);
		} else {
			// Create new device
			createDevice(apiPayload, {
				onSuccess: () => {
					// Reset form and close dialog on success
					newDeviceForm.reset();
					setIsOpen(false);
				},
				onError: (error) => {
					// Keep dialog open on error
					console.error("Failed to create device:", error);
				},
			});
		}
	};

	return (
		<Dialog open={isOpen} onOpenChange={setIsOpen}>
			{trigger ? (
				<DialogTrigger asChild>
					{trigger}
				</DialogTrigger>
			) : (
				<DialogTrigger asChild>
					<Button variant="outline" size="sm" className="w-full mt-4 gap-1 border-indigo-200 text-indigo-700 hover:bg-indigo-50 hover:border-indigo-300">
						<Plus className="h-4 w-4" />
						Add Custom Device
					</Button>
				</DialogTrigger>
			)}
			<DialogContent className="sm:max-w-[425px]">
				<Form {...newDeviceForm}>
					<form onSubmit={newDeviceForm.handleSubmit(onSubmit)}>
						<CreateNewDeviceHeader isEditMode={isEditMode} />
						<NewDeviceForm form={newDeviceForm} />
						<CreateNewDeviceFooter 
							onCancel={() => setIsOpen(false)} 
							isEditMode={isEditMode}
						/>
					</form>
				</Form>
			</DialogContent>
		</Dialog>
	);
};

export default NewDeviceDialog;
