
import { useRef, useState } from "react";

import {
  Sparkles,
  Home,
  ImagePlus,
  Video,
  User,
  WandSparkles,
  ArrowRight,
  Clock3,
  Upload,
  Settings,
  ChevronLeft,
  Download,
  X,
  ScanFace,
  Image as ImageIcon,
  RefreshCw
} from "lucide-react";

import {
  generateAIImage,
  generateFaceImage,
  getImageUrl,
  uploadImage,
  generateAnimation
} from "./services/api";

type Screen = "home" | "generate" | "face" | "animate" | "profile";

type AnimationStyle =
  | "pixel_reveal"
  | "particle_explosion"
  | "neon_flow"
  | "pixel_disintegration"
  | "cinematic_reveal";

function App() {
  const [activeScreen, setActiveScreen] = useState<Screen>("home");

  // Normal AI image generation
  const [prompt, setPrompt] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedImage, setGeneratedImage] = useState<string | null>(null);
  const [imageError, setImageError] = useState("");

  // Face AI generation
  const [faceFile, setFaceFile] = useState<File | null>(null);
  const [facePreview, setFacePreview] = useState<string | null>(null);
  const [facePrompt, setFacePrompt] = useState("");
  const [faceResult, setFaceResult] = useState<string | null>(null);
  const [faceError, setFaceError] = useState("");
  const [isFaceGenerating, setIsFaceGenerating] = useState(false);

  // Animation
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [uploadedFilename, setUploadedFilename] = useState("");

  const [duration, setDuration] = useState(12);
  const [cellSize, setCellSize] = useState(4);
  const [animationStyle, setAnimationStyle] =
    useState<AnimationStyle>("cinematic_reveal");

  const [isUploading, setIsUploading] = useState(false);
  const [isAnimating, setIsAnimating] = useState(false);
  const [animationError, setAnimationError] = useState("");
  const [videoUrl, setVideoUrl] = useState<string | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const faceInputRef = useRef<HTMLInputElement>(null);

  const navigation = [
    { id: "home" as Screen, label: "Home", icon: Home },
    { id: "generate" as Screen, label: "Generate", icon: WandSparkles },
    { id: "face" as Screen, label: "Face AI", icon: ScanFace },
    { id: "animate" as Screen, label: "Animate", icon: Video },
    { id: "profile" as Screen, label: "Profile", icon: User },
  ];

  function openScreen(screen: Screen) {
    setActiveScreen(screen);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function getErrorMessage(error: any, fallback: string) {
    return (
      error.response?.data?.detail ||
      error.message ||
      fallback
    );
  }

  // ==================================================
  // NORMAL AI IMAGE GENERATION
  // ==================================================

  async function handleGenerateImage() {
    if (prompt.trim().length < 3) {
      setImageError("Please enter at least 3 characters.");
      return;
    }

    try {
      setIsGenerating(true);
      setImageError("");
      setGeneratedImage(null);

      const result = await generateAIImage(prompt);

      setGeneratedImage(getImageUrl(result.image_url));
    } catch (error: any) {
      console.error(error);
      setImageError(getErrorMessage(error, "Unable to generate image."));
    } finally {
      setIsGenerating(false);
    }
  }

  // ==================================================
  // FACE AI IMAGE GENERATION
  // ==================================================

  function handleFaceFileChange(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const file = event.target.files?.[0];

    if (!file) return;

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setFaceError("Please select a JPG, PNG or WEBP image.");
      event.target.value = "";
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setFaceError("Image size must not exceed 10 MB.");
      event.target.value = "";
      return;
    }

    if (facePreview) {
      URL.revokeObjectURL(facePreview);
    }

    setFaceFile(file);
    setFacePreview(URL.createObjectURL(file));
    setFaceResult(null);
    setFaceError("");
  }

  function clearFaceImage() {
    if (facePreview) {
      URL.revokeObjectURL(facePreview);
    }

    setFaceFile(null);
    setFacePreview(null);
    setFaceResult(null);
    setFaceError("");

    if (faceInputRef.current) {
      faceInputRef.current.value = "";
    }
  }

  async function handleGenerateFaceImage() {
    if (!faceFile) {
      setFaceError("Please upload your photo first.");
      return;
    }

    if (facePrompt.trim().length < 3) {
      setFaceError("Please enter a prompt with at least 3 characters.");
      return;
    }

    try {
      setIsFaceGenerating(true);
      setFaceError("");
      setFaceResult(null);

      const result = await generateFaceImage(
        faceFile,
        facePrompt.trim()
      );

      setFaceResult(getImageUrl(result.image_url));
    } catch (error: any) {
      console.error(error);

      setFaceError(
        getErrorMessage(error, "Face image generation failed.")
      );
    } finally {
      setIsFaceGenerating(false);
    }
  }

  // ==================================================
  // ANIMATION IMAGE UPLOAD
  // ==================================================

  function handleFileChange(
    event: React.ChangeEvent<HTMLInputElement>
  ) {
    const file = event.target.files?.[0];

    if (!file) return;

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setAnimationError("Please select a JPG, PNG or WEBP image.");
      event.target.value = "";
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setAnimationError("Image size must not exceed 10 MB.");
      event.target.value = "";
      return;
    }

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }

    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setUploadedFilename("");
    setVideoUrl(null);
    setAnimationError("");
  }

  function clearSelectedImage() {
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }

    setSelectedFile(null);
    setPreviewUrl(null);
    setUploadedFilename("");
    setVideoUrl(null);

    if (fileInputRef.current) {
      fileInputRef.current.value = "";
    }
  }

  async function handleUploadImage(): Promise<string | null> {
    if (!selectedFile) {
      setAnimationError("Please select an image first.");
      return null;
    }

    try {
      setIsUploading(true);

      const result = await uploadImage(selectedFile);

      setUploadedFilename(result.filename);

      return result.filename;
    } catch (error: any) {
      setAnimationError(
        getErrorMessage(error, "Image upload failed.")
      );

      return null;
    } finally {
      setIsUploading(false);
    }
  }

  // ==================================================
  // CREATE ANIMATION
  // ==================================================

  async function handleCreateAnimation() {
    setAnimationError("");
    setVideoUrl(null);

    try {
      let filename = uploadedFilename;

      if (!filename && generatedImage && !selectedFile) {
        setIsUploading(true);

        const imageResponse = await fetch(generatedImage);

        if (!imageResponse.ok) {
          throw new Error("Unable to retrieve generated image.");
        }

        const imageBlob = await imageResponse.blob();

        const generatedFile = new File(
          [imageBlob],
          "ai-generated-image.jpg",
          { type: imageBlob.type || "image/jpeg" }
        );

        const uploadResult = await uploadImage(generatedFile);
        filename = uploadResult.filename;

        setUploadedFilename(filename);
        setIsUploading(false);
      }

      if (!filename && selectedFile) {
        filename = await handleUploadImage() || "";
      }

      if (!filename) {
        throw new Error("Please select or generate an image first.");
      }

      setIsAnimating(true);

      const result = await generateAnimation(
        filename,
        duration,
        cellSize,
        animationStyle
      );

      setVideoUrl(getImageUrl(result.video_url));
    } catch (error: any) {
      console.error(error);

      setAnimationError(
        getErrorMessage(error, "Animation generation failed.")
      );
    } finally {
      setIsUploading(false);
      setIsAnimating(false);
    }
  }

  function useGeneratedImageForAnimation() {
    if (!generatedImage) return;

    clearSelectedImage();
    setUploadedFilename("");
    setVideoUrl(null);
    setAnimationError("");

    openScreen("animate");
  }

  // ==================================================
  // HOME SCREEN
  // ==================================================

  function renderHome() {
    return (
      <>
        <div className="mb-7">
          <p className="text-sm text-purple-400 mb-2">
            YOUR CREATIVE SPACE
          </p>

          <h2 className="text-3xl font-bold leading-tight">
            Create beyond
            <span className="text-purple-400"> imagination.</span>
          </h2>

          <p className="text-gray-400 text-sm leading-6 mt-3">
            Generate beautiful AI images, transform portraits
            and create cinematic particle animations.
          </p>
        </div>

        <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-[#32135c] via-[#211039] to-[#11111b] p-6 mb-8 border border-purple-500/20">
          <div className="absolute w-48 h-48 bg-purple-500/30 blur-[80px] rounded-full -right-10 -top-10" />

          <div className="relative">
            <div className="inline-flex items-center gap-2 bg-white/10 rounded-full px-3 py-2 text-xs mb-5">
              <Sparkles size={14} />
              AI POWERED CREATIVITY
            </div>

            <h3 className="text-2xl font-bold leading-tight mb-3">
              Your imagination.
              <br />
              Our technology.
            </h3>

            <p className="text-sm text-gray-300 leading-6 mb-6">
              Turn simple ideas and ordinary photos into
              extraordinary creations.
            </p>

            <button
              onClick={() => openScreen("generate")}
              className="bg-white text-black rounded-xl px-5 py-3 font-semibold text-sm flex items-center gap-2"
            >
              Explore Studio
              <ArrowRight size={17} />
            </button>
          </div>
        </section>

        <section className="mb-8">
          <h3 className="text-xl font-bold mb-4">Create</h3>

          <button
            onClick={() => openScreen("generate")}
            className="w-full text-left rounded-2xl bg-[#13131c] border border-white/10 p-5 mb-4"
          >
            <WandSparkles className="text-purple-400 mb-4" size={28} />
            <h4 className="text-lg font-semibold mb-2">
              AI Image Generator
            </h4>
            <p className="text-sm text-gray-400">
              Describe your imagination and generate stunning images.
            </p>
          </button>

          <button
            onClick={() => openScreen("face")}
            className="w-full text-left rounded-2xl bg-[#13131c] border border-purple-500/30 p-5 mb-4"
          >
            <ScanFace className="text-purple-400 mb-4" size={28} />
            <h4 className="text-lg font-semibold mb-2">
              AI Face Generator
            </h4>
            <p className="text-sm text-gray-400">
              Transform your portrait with AI while using your photo as a reference.
            </p>
          </button>

          <button
            onClick={() => openScreen("animate")}
            className="w-full text-left rounded-2xl bg-[#13131c] border border-white/10 p-5"
          >
            <Video className="text-pink-400 mb-4" size={28} />
            <h4 className="text-lg font-semibold mb-2">
              Particle Animation
            </h4>
            <p className="text-sm text-gray-400">
              Transform your photos into cinematic particle videos.
            </p>
          </button>
        </section>

        <section className="grid grid-cols-2 gap-3 mb-6">
          <button
            onClick={() => openScreen("generate")}
            className="text-left bg-[#13131c] rounded-xl p-4 border border-white/10"
          >
            <ImagePlus className="text-purple-400 mb-3" />
            <p className="font-semibold text-sm">AI Images</p>
            <p className="text-xs text-gray-500 mt-1">Text to image</p>
          </button>

          <button
            onClick={() => openScreen("profile")}
            className="text-left bg-[#13131c] rounded-xl p-4 border border-white/10"
          >
            <Clock3 className="text-pink-400 mb-3" />
            <p className="font-semibold text-sm">My Creations</p>
            <p className="text-xs text-gray-500 mt-1">View your work</p>
          </button>
        </section>
      </>
    );
  }

  // ==================================================
  // NORMAL AI GENERATOR SCREEN
  // ==================================================

  function renderGenerate() {
    return (
      <section>
        <button
          onClick={() => openScreen("home")}
          className="flex items-center gap-2 text-gray-400 text-sm mb-6"
        >
          <ChevronLeft size={18} />
          Back to Home
        </button>

        <div className="mb-7">
          <div className="w-14 h-14 rounded-2xl bg-purple-500/15 text-purple-400 flex items-center justify-center mb-5">
            <WandSparkles size={28} />
          </div>

          <h2 className="text-3xl font-bold">
            AI Image Generator
          </h2>

          <p className="text-sm text-gray-400 mt-3 leading-6">
            Describe the image you imagine. Our AI will turn your words into an image.
          </p>
        </div>

        <div className="bg-[#13131c] border border-white/10 rounded-2xl p-5">
          <label className="block text-sm font-semibold mb-3">
            Describe your image
          </label>

          <textarea
            value={prompt}
            onChange={(event) => {
              setPrompt(event.target.value);
              setImageError("");
            }}
            placeholder="A futuristic city at sunset, cinematic lighting..."
            maxLength={1000}
            rows={5}
            className="w-full resize-none rounded-xl bg-[#08080d] border border-white/10 p-4 text-sm text-white placeholder:text-gray-600 outline-none focus:border-purple-500"
          />

          <p className="text-right text-xs text-gray-500 mt-2">
            {prompt.length}/1000
          </p>

          <button
            onClick={handleGenerateImage}
            disabled={isGenerating || prompt.trim().length < 3}
            className="w-full mt-5 rounded-xl bg-purple-600 disabled:opacity-40 py-4 font-semibold flex items-center justify-center gap-2"
          >
            {isGenerating ? (
              <>
                <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Generating...
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Generate Image
              </>
            )}
          </button>

          {imageError && (
            <p className="mt-4 p-3 rounded-xl bg-red-500/10 text-red-400 text-sm">
              {imageError}
            </p>
          )}

          {generatedImage && (
            <div className="mt-6">
              <h3 className="font-semibold mb-3">
                Your Generated Image
              </h3>

              <img
                src={generatedImage}
                alt="AI generated artwork"
                className="w-full rounded-xl border border-white/10"
              />

              <a
                href={generatedImage}
                download="pixelmotion-generated.jpg"
                className="block text-center mt-4 rounded-xl bg-white/10 py-3 text-sm font-semibold"
              >
                <Download size={16} className="inline mr-2" />
                Download Image
              </a>

              <button
                onClick={useGeneratedImageForAnimation}
                className="w-full mt-3 rounded-xl bg-purple-600 py-3 font-semibold"
              >
                Animate This Image
              </button>
            </div>
          )}
        </div>
      </section>
    );
  }

  // ==================================================
  // FACE AI GENERATOR SCREEN
  // ==================================================

  function renderFaceGenerator() {
    return (
      <section>
        <button
          onClick={() => openScreen("home")}
          className="flex items-center gap-2 text-gray-400 text-sm mb-6"
        >
          <ChevronLeft size={18} />
          Back to Home
        </button>

        <div className="mb-7">
          <div className="w-14 h-14 rounded-2xl bg-purple-500/15 text-purple-400 flex items-center justify-center mb-5">
            <ScanFace size={28} />
          </div>

          <h2 className="text-3xl font-bold">
            AI Face Generator
          </h2>

          <p className="text-sm text-gray-400 mt-3 leading-6">
            Upload your portrait and describe how you want to transform your photo.
          </p>
        </div>

        <input
          ref={faceInputRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          onChange={handleFaceFileChange}
          className="hidden"
        />

        <div className="bg-[#13131c] border border-white/10 rounded-2xl p-5">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold">Your Reference Photo</h3>
            {faceFile && (
              <button
                onClick={clearFaceImage}
                className="text-gray-400 p-2"
                aria-label="Remove reference photo"
              >
                <X size={19} />
              </button>
            )}
          </div>

          {!facePreview ? (
            <button
              type="button"
              onClick={() => faceInputRef.current?.click()}
              className="w-full border-2 border-dashed border-white/20 rounded-xl p-8 flex flex-col items-center text-center active:bg-white/5"
            >
              <Upload size={38} className="text-purple-400 mb-4" />

              <h4 className="font-semibold">
                Upload Your Photo
              </h4>

              <p className="text-xs text-gray-500 mt-2">
                Select a clear portrait with a visible face
              </p>

              <span className="text-xs text-gray-600 mt-3">
                JPG, PNG or WEBP · Maximum 10 MB
              </span>
            </button>
          ) : (
            <div>
              <img
                src={facePreview}
                alt="Your reference portrait"
                className="w-full max-h-96 object-contain rounded-xl bg-black border border-white/10"
              />

              <p className="text-xs text-gray-500 mt-3 break-all">
                {faceFile?.name}
              </p>

              <button
                onClick={() => faceInputRef.current?.click()}
                className="w-full mt-3 rounded-xl bg-white/5 py-3 text-sm font-medium"
              >
                <RefreshCw size={15} className="inline mr-2" />
                Change Photo
              </button>
            </div>
          )}

          <div className="mt-7">
            <label className="block text-sm font-semibold mb-3">
              Describe Your Transformation
            </label>

            <textarea
              value={facePrompt}
              onChange={(event) => {
                setFacePrompt(event.target.value);
                setFaceError("");
              }}
              placeholder="Example: Create a professional cinematic portrait of me wearing a black suit, with dramatic studio lighting and a luxury background..."
              maxLength={1000}
              rows={5}
              className="w-full resize-none rounded-xl bg-[#08080d] border border-white/10 p-4 text-sm text-white placeholder:text-gray-600 outline-none focus:border-purple-500"
            />

            <p className="text-right text-xs text-gray-500 mt-2">
              {facePrompt.length}/1000
            </p>
          </div>

          <div className="mt-5 rounded-xl bg-purple-500/10 border border-purple-500/20 p-4">
            <div className="flex gap-3">
              <ImageIcon size={20} className="text-purple-400 shrink-0" />
              <p className="text-xs text-gray-300 leading-5">
                Your uploaded photo will be used as a visual reference.
                AI may change some facial details, so exact identity preservation
                is not guaranteed.
              </p>
            </div>
          </div>

          {faceError && (
            <div className="mt-5 p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
              {faceError}
            </div>
          )}

          <button
            onClick={handleGenerateFaceImage}
            disabled={
              !faceFile ||
              facePrompt.trim().length < 3 ||
              isFaceGenerating
            }
            className="w-full mt-6 rounded-xl bg-purple-600 hover:bg-purple-500 disabled:opacity-40 py-4 font-semibold flex items-center justify-center gap-2"
          >
            {isFaceGenerating ? (
              <>
                <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Creating Your Image...
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Generate Face Image
              </>
            )}
          </button>
        </div>

        {isFaceGenerating && (
          <div className="mt-5 rounded-2xl bg-[#13131c] border border-white/10 p-5 text-center">
            <div className="w-10 h-10 border-4 border-purple-500/20 border-t-purple-500 rounded-full animate-spin mx-auto mb-4" />
            <p className="font-semibold">AI is transforming your photo</p>
            <p className="text-xs text-gray-500 mt-2">
              This can take a few minutes. Please keep the app open.
            </p>
          </div>
        )}

        {faceResult && (
          <div className="mt-6 bg-[#13131c] border border-purple-500/30 rounded-2xl p-5">
            <h3 className="font-semibold mb-4">
              Your AI Generated Portrait
            </h3>

            <img
              src={faceResult}
              alt="AI generated portrait"
              className="w-full rounded-xl border border-white/10"
            />

            <a
              href={faceResult}
              download="pixelmotion-face-ai.jpg"
              className="mt-4 w-full rounded-xl bg-purple-600 py-3 flex justify-center items-center gap-2 font-semibold text-sm"
            >
              <Download size={18} />
              Download Image
            </a>

            <button
              onClick={() => {
                setFaceResult(null);
                setFaceError("");
              }}
              className="w-full mt-3 rounded-xl bg-white/10 py-3 text-sm font-semibold"
            >
              Create Another Version
            </button>
          </div>
        )}
      </section>
    );
  }

  // ==================================================
  // ANIMATION STUDIO
  // ==================================================

  function renderAnimate() {
    const hasImage = Boolean(selectedFile || generatedImage);

    return (
      <section>
        <button
          onClick={() => openScreen("home")}
          className="flex items-center gap-2 text-gray-400 text-sm mb-6"
        >
          <ChevronLeft size={18} />
          Back to Home
        </button>

        <div className="mb-7">
          <div className="w-14 h-14 rounded-2xl bg-pink-500/15 text-pink-400 flex items-center justify-center mb-5">
            <Video size={28} />
          </div>

          <h2 className="text-3xl font-bold">
            Animation Studio
          </h2>

          <p className="text-sm text-gray-400 mt-3 leading-6">
            Transform your photos into cinematic pixel particle animations.
          </p>
        </div>

        <input
          ref={fileInputRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          onChange={handleFileChange}
          className="hidden"
        />

        <div className="bg-[#13131c] border border-white/10 rounded-2xl p-5">
          {!selectedFile && !generatedImage && (
            <button
              onClick={() => fileInputRef.current?.click()}
              className="w-full border-2 border-dashed border-white/20 rounded-xl p-8 flex flex-col items-center text-center active:bg-white/5"
            >
              <Upload size={36} className="text-pink-400 mb-4" />
              <h3 className="font-semibold">Select a photo</h3>
              <p className="text-xs text-gray-500 mt-2">
                Choose an image from your phone
              </p>
              <span className="text-xs text-gray-600 mt-3">
                JPG, PNG or WEBP · Maximum 10 MB
              </span>
            </button>
          )}

          {hasImage && (
            <div>
              <div className="flex justify-between items-center mb-3">
                <h3 className="font-semibold">Selected Image</h3>
                <button
                  onClick={() => {
                    clearSelectedImage();
                    setVideoUrl(null);
                  }}
                  className="text-gray-400 p-2"
                  aria-label="Remove selected image"
                >
                  <X size={20} />
                </button>
              </div>

              <img
                src={previewUrl || generatedImage || ""}
                alt="Selected animation source"
                className="w-full rounded-xl border border-white/10 max-h-80 object-contain bg-black"
              />

              {selectedFile && (
                <p className="text-xs text-gray-500 mt-2">
                  {selectedFile.name}
                </p>
              )}

              {generatedImage && !selectedFile && (
                <p className="text-xs text-purple-400 mt-2">
                  AI-generated image selected
                </p>
              )}

              <button
                onClick={() => fileInputRef.current?.click()}
                className="w-full mt-3 rounded-xl bg-white/5 py-3 text-sm font-medium"
              >
                Choose Another Photo
              </button>
            </div>
          )}

          <div className="mt-7">
            <h3 className="text-sm font-semibold mb-3">
              Choose Animation Style
            </h3>

            <div className="grid grid-cols-2 gap-3">
              {[
                {
                  id: "pixel_reveal",
                  name: "Pixel Reveal",
                  description: "Smooth pixel assembly",
                  emoji: "🟣"
                },
                {
                  id: "particle_explosion",
                  name: "Particle Explosion",
                  description: "Particles burst outward",
                  emoji: "💥"
                },
                {
                  id: "neon_flow",
                  name: "Neon Flow",
                  description: "Glowing flowing particles",
                  emoji: "✨"
                },
                {
                  id: "pixel_disintegration",
                  name: "Disintegration",
                  description: "Image breaks into pixels",
                  emoji: "🌌"
                },
                {
                  id: "cinematic_reveal",
                  name: "Cinematic Reveal",
                  description: "Smooth cinematic assembly",
                  emoji: "🎬"
                }
              ].map((style) => (
                <button
                  key={style.id}
                  type="button"
                  onClick={() =>
                    setAnimationStyle(style.id as AnimationStyle)
                  }
                  className={`text-left rounded-xl border p-4 transition ${
                    animationStyle === style.id
                      ? "border-purple-500 bg-purple-500/15"
                      : "border-white/10 bg-[#08080d]"
                  }`}
                >
                  <span className="text-2xl">{style.emoji}</span>
                  <p className="font-semibold text-sm mt-3">
                    {style.name}
                  </p>
                  <p className="text-xs text-gray-500 mt-1">
                    {style.description}
                  </p>
                  {animationStyle === style.id && (
                    <p className="text-xs text-purple-400 mt-3 font-semibold">
                      ✓ Selected
                    </p>
                  )}
                </button>
              ))}
            </div>
          </div>

          <div className="mt-7">
            <label className="flex justify-between text-sm font-semibold">
              Animation Duration
              <span className="text-purple-400">{duration} seconds</span>
            </label>
            <input
              type="range"
              min="3"
              max="30"
              step="1"
              value={duration}
              onChange={(event) => setDuration(Number(event.target.value))}
              className="w-full mt-4 accent-purple-500"
            />
            <div className="flex justify-between text-xs text-gray-500">
              <span>3 seconds</span>
              <span>30 seconds</span>
            </div>
          </div>

          <div className="mt-7">
            <label className="flex justify-between text-sm font-semibold">
              Particle Cell Size
              <span className="text-purple-400">{cellSize}px</span>
            </label>
            <input
              type="range"
              min="2"
              max="20"
              step="1"
              value={cellSize}
              onChange={(event) => setCellSize(Number(event.target.value))}
              className="w-full mt-4 accent-pink-500"
            />
            <div className="flex justify-between text-xs text-gray-500">
              <span>Small particles</span>
              <span>Large particles</span>
            </div>
          </div>

          {animationError && (
            <div className="mt-5 p-3 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm">
              {animationError}
            </div>
          )}

          <button
            onClick={handleCreateAnimation}
            disabled={!hasImage || isUploading || isAnimating}
            className="w-full mt-7 rounded-xl bg-pink-600 hover:bg-pink-500 disabled:opacity-40 py-4 font-semibold flex items-center justify-center gap-2"
          >
            {isUploading ? (
              "Uploading Photo..."
            ) : isAnimating ? (
              <>
                <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                Creating Animation...
              </>
            ) : (
              <>
                <Sparkles size={18} />
                Create Animation
              </>
            )}
          </button>
        </div>

        {videoUrl && (
          <div className="mt-6 bg-[#13131c] border border-white/10 rounded-2xl p-5">
            <h3 className="font-semibold mb-4">
              Your Animation Is Ready!
            </h3>
            <video
              src={videoUrl}
              controls
              playsInline
              className="w-full rounded-xl bg-black"
            />
            <a
              href={videoUrl}
              download="pixelmotion-animation.mp4"
              className="mt-4 w-full rounded-xl bg-purple-600 py-3 flex justify-center items-center gap-2 font-semibold text-sm"
            >
              <Download size={18} />
              Download MP4
            </a>
          </div>
        )}
      </section>
    );
  }

  // ==================================================
  // PROFILE
  // ==================================================

  function renderProfile() {
    return (
      <section>
        <div className="mb-7">
          <h2 className="text-3xl font-bold">Profile</h2>
          <p className="text-sm text-gray-400 mt-2">
            Your PixelMotion workspace.
          </p>
        </div>

        <div className="bg-[#13131c] border border-white/10 rounded-2xl p-6 flex items-center gap-4">
          <div className="w-14 h-14 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center">
            <User size={27} />
          </div>
          <div>
            <h3 className="font-semibold">PixelMotion User</h3>
            <p className="text-xs text-gray-500">
              Creative Studio Member
            </p>
          </div>
        </div>

        <div className="mt-5 bg-[#13131c] border border-white/10 rounded-2xl p-5">
          <div className="flex items-center gap-3">
            <Settings className="text-purple-400" />
            <span className="font-medium">App Settings</span>
          </div>
          <p className="text-xs text-gray-500 mt-3">
            Preferences and account settings will be added later.
          </p>
        </div>

        <div className="mt-5 bg-[#13131c] border border-white/10 rounded-2xl p-5">
          <div className="flex items-center gap-3">
            <Clock3 className="text-pink-400" />
            <span className="font-medium">My Creations</span>
          </div>
          <p className="text-xs text-gray-500 mt-3">
            Your generated images and animations will appear here.
          </p>
        </div>
      </section>
    );
  }

  // ==================================================
  // MAIN APP LAYOUT
  // ==================================================

  return (
    <div className="min-h-screen bg-[#08080d] text-white pb-24">
      <header className="sticky top-0 z-40 bg-[#08080d]/95 backdrop-blur-xl border-b border-white/10 px-5 py-4">
        <div className="max-w-lg mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-purple-600 flex items-center justify-center">
              <Sparkles size={22} />
            </div>
            <div>
              <h1 className="font-bold text-lg tracking-tight">
                PixelMotion
              </h1>
              <p className="text-[10px] text-gray-500 tracking-widest">
                AI CREATIVE STUDIO
              </p>
            </div>
          </div>

          <button
            onClick={() => openScreen("profile")}
            className="w-10 h-10 rounded-full bg-white/5 border border-white/10 flex items-center justify-center"
          >
            <User size={19} />
          </button>
        </div>
      </header>

      <main className="w-full max-w-lg mx-auto px-5 pt-7">
        {activeScreen === "home" && renderHome()}
        {activeScreen === "generate" && renderGenerate()}
        {activeScreen === "face" && renderFaceGenerator()}
        {activeScreen === "animate" && renderAnimate()}
        {activeScreen === "profile" && renderProfile()}
      </main>

      <nav className="fixed bottom-0 left-0 right-0 z-50 bg-[#111118]/95 backdrop-blur-xl border-t border-white/10">
        <div className="max-w-lg mx-auto grid grid-cols-5 py-3">
          {navigation.map((item) => {
            const Icon = item.icon;
            const isActive = activeScreen === item.id;

            return (
              <button
                key={item.id}
                onClick={() => openScreen(item.id)}
                aria-label={item.label}
                aria-current={isActive ? "page" : undefined}
                className={`flex flex-col items-center gap-1 transition ${
                  isActive ? "text-purple-400" : "text-gray-500"
                }`}
              >
                <Icon size={21} />
                <span className="text-[10px] font-medium">
                  {item.label}
                </span>
              </button>
            );
          })}
        </div>
      </nav>
    </div>
  );
}

export default App;
