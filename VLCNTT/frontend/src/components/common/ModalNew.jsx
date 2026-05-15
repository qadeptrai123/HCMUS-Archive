import { Dialog, DialogBackdrop, DialogPanel, DialogTitle } from '@headlessui/react'
import { ExclamationTriangleIcon, PencilIcon, KeyIcon } from '@heroicons/react/24/outline'

const Modal = ({ 
  open, 
  onClose, 
  title, 
  children, 
  onConfirm, 
  onCancel,
  confirmText = "Confirm",
  cancelText = "Cancel",
  confirmButtonColor = "bg-green-600 hover:bg-green-500",
  icon = "edit",
  loading = false
}) => {
  const iconComponents = {
    edit: PencilIcon,
    warning: ExclamationTriangleIcon,
    key: KeyIcon
  };

  const IconComponent = iconComponents[icon] || PencilIcon;
  
  const iconBgColors = {
    edit: "bg-green-100",
    warning: "bg-red-100", 
    key: "bg-blue-100"
  };
  
  const iconColors = {
    edit: "text-green-600",
    warning: "text-red-600",
    key: "text-blue-600"
  };

  return (
    <Dialog open={open} onClose={onClose} className="relative z-50">
      <DialogBackdrop
        transition
        className="fixed inset-0 bg-gray-500/75 transition-opacity data-[closed]:opacity-0 data-[enter]:duration-300 data-[enter]:ease-out data-[leave]:duration-200 data-[leave]:ease-in"
      />

      <div className="fixed inset-0 z-10 w-screen overflow-y-auto">
        <div className="flex min-h-full items-center justify-center p-4">
          <DialogPanel
            transition
            className="relative transform overflow-hidden rounded-lg bg-white text-left shadow-xl transition-all data-[closed]:translate-y-4 data-[closed]:opacity-0 data-[enter]:duration-300 data-[enter]:ease-out data-[leave]:duration-200 data-[leave]:ease-in w-full max-w-md mx-auto data-[closed]:sm:translate-y-0 data-[closed]:sm:scale-95"
          >
            <div className="bg-white px-6 pt-6 pb-4">
              <div className="flex items-start">
                <div className={`flex size-12 shrink-0 items-center justify-center rounded-full ${iconBgColors[icon]} mr-4`}>
                  <IconComponent aria-hidden="true" className={`size-6 ${iconColors[icon]}`} />
                </div>
                <div className="flex-1 text-left">
                  <DialogTitle as="h3" className="text-lg font-semibold text-gray-900 mb-2">
                    {title}
                  </DialogTitle>
                  <div>
                    {children}
                  </div>
                </div>
              </div>
            </div>
            <div className="bg-gray-50 px-6 py-4 flex flex-col-reverse gap-3 sm:flex-row-reverse sm:gap-3">
              <button
                type="button"
                onClick={onConfirm}
                disabled={loading}
                className={`inline-flex w-full justify-center rounded-md ${confirmButtonColor} px-4 py-2 text-sm font-semibold text-white shadow-sm sm:w-auto disabled:opacity-50 disabled:cursor-not-allowed`}
              >
                {loading ? 'Loading...' : confirmText}
              </button>
              <button
                type="button"
                onClick={onCancel || onClose}
                disabled={loading}
                className="inline-flex w-full justify-center rounded-md bg-white px-4 py-2 text-sm font-semibold text-gray-900 shadow-sm ring-1 ring-inset ring-gray-300 hover:bg-gray-50 sm:w-auto disabled:opacity-50"
              >
                {cancelText}
              </button>
            </div>
          </DialogPanel>
        </div>
      </div>
    </Dialog>
  );
};

export default Modal;
