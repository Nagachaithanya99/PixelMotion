
import axios from "axios";

const configuredApiUrl = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
const API_BASE_URL = `${/^https?:\/\//i.test(configuredApiUrl) ? "" : "https://"}${configuredApiUrl}`.replace(/\/$/, "");

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 180000,
});

export type AnimationStyle =
  | "pixel_reveal"
  | "particle_explosion"
  | "neon_flow"
  | "pixel_disintegration"
  | "cinematic_reveal";

export interface AIImageResponse {
  message: string;
  image_filename: string;
  image_url: string;
  status: string;
}

export interface ImageUploadResponse {
  message: string;
  filename: string;
  file_path: string;
  file_size: number;
}

export interface AnimationResponse {
  success: boolean;
  message: string;
  source_image: string;
  video_filename: string;
  video_path: string;
  video_url: string;
  duration: number;
  total_particles: number;
}

// Face AI generation response
export interface FaceGenerationResponse {
  success: boolean;
  message: string;
  image_filename: string;
  image_url: string;
  file_size: number;
  reference_filename?: string;
}

export async function generateAIImage(
  prompt: string
): Promise<AIImageResponse> {
  const response = await api.post<AIImageResponse>(
    "/api/ai/generate",
    {
      prompt: prompt.trim(),
    }
  );

  return response.data;
}

// Face-preserving AI image generation
export async function generateFaceImage(
  file: File,
  prompt: string
): Promise<FaceGenerationResponse> {
  const formData = new FormData();

  formData.append("image", file);
  formData.append("prompt", prompt.trim());

  const response = await api.post<FaceGenerationResponse>(
    "/api/face-generation/generate",
    formData,
    {
      timeout: 300000,
    }
  );

  return response.data;
}

export async function uploadImage(
  file: File
): Promise<ImageUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await api.post<ImageUploadResponse>(
    "/api/upload/",
    formData
  );

  return response.data;
}

export async function generateAnimation(
  filename: string,
  duration: number = 12,
  cellSize: number = 4,
  animationStyle: AnimationStyle = "cinematic_reveal"
): Promise<AnimationResponse> {
  const response = await api.post<AnimationResponse>(
    "/api/animation/generate",
    {
      filename,
      animation_style: animationStyle,
      duration,
      cell_size: cellSize,
      movement_speed: 1.0,
      background_color: "#000000",
    }
  );

  return response.data;
}

export function getImageUrl(imageUrl: string): string {
  return new URL(imageUrl, `${API_BASE_URL}/`).toString();
}

export default api;
