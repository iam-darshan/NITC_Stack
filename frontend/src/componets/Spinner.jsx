import { LoaderCircle } from "lucide-react";

export default function Spinner() {
    return (
        <div className="flex flex-col items-center justify-center py-16 gap-3">
            <LoaderCircle className="w-8 h-8 animate-spin text-blue-600" />
            <p className="text-sm text-gray-500">
                Loading materials...
            </p>
        </div>
    );
}