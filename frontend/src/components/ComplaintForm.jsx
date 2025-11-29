import React, { useState } from 'react';
import { useForm } from 'react-hook-form';
import { complaints } from '../services/api';
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Label } from "@/components/ui/label"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { toast } from "sonner"
import { Loader2 } from "lucide-react"

const ComplaintForm = ({ onSuccess }) => {
  const { register, handleSubmit, reset } = useForm();
  const [loading, setLoading] = useState(false);
  const [preview, setPreview] = useState(null);
  const [base64Img, setBase64Img] = useState(null);

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
        setBase64Img(reader.result);
      };
      reader.readAsDataURL(file);
    }
  };

  const onSubmit = async (data) => {
    if (!base64Img) {
        toast.error("Please upload an image for AI analysis.");
        return;
    }
    setLoading(true);
    try {
      const payload = {
        description: data.description,
        location: data.location,
        image_base64: base64Img
      };
      await complaints.create(payload);
      toast.success("Complaint submitted and analyzed successfully!");
      reset();
      setPreview(null);
      setBase64Img(null);
      if(onSuccess) onSuccess();
    } catch (e) {
      toast.error("Failed to submit complaint.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Card className="w-full max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>File a New Complaint</CardTitle>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-2">
            <Label>Description of Issue</Label>
            <Textarea 
                {...register("description", { required: true })} 
                placeholder="Describe the problem (e.g., deep pothole near the market)..." 
                rows={4}
            />
          </div>
          
          <div className="space-y-2">
            <Label>Location</Label>
            <Input 
                {...register("location", { required: true })} 
                placeholder="Street Address or Landmark" 
            />
          </div>

          <div className="space-y-2">
            <Label>Upload Photo (Required for AI Analysis)</Label>
            <Input 
                type="file" 
                accept="image/*" 
                onChange={handleImageChange}
            />
            {preview && (
                <div className="mt-2">
                    <img src={preview} alt="Preview" className="h-48 w-full object-cover rounded-md" />
                </div>
            )}
          </div>

          <Button type="submit" className="w-full" disabled={loading}>
            {loading ? <><Loader2 className="mr-2 h-4 w-4 animate-spin" /> Analyzing & Submitting...</> : "Submit Complaint"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
};

export default ComplaintForm;
