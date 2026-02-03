import { useState } from 'react'

interface UploadFormProps {
  onFileSelect: (file: File | null) => void
}

const UploadForm = ({ onFileSelect }: UploadFormProps) => {
  const [fileName, setFileName] = useState('')

  const handleChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0] || null
    setFileName(file?.name || '')
    onFileSelect(file)
  }

  return (
    <div className="border-2 border-dashed border-gray-300 rounded-xl p-6 text-center">
      <input
        type="file"
        accept="video/*"
        onChange={handleChange}
        className="hidden"
        id="video-upload"
      />
      <label htmlFor="video-upload" className="cursor-pointer">
        <div className="text-gray-600">
          <p className="font-medium">Drag & drop or click to upload</p>
          <p className="text-sm">MP4, MOV up to 500MB</p>
          {fileName && <p className="mt-2 text-xs text-primary-600">{fileName}</p>}
        </div>
      </label>
    </div>
  )
}

export default UploadForm
