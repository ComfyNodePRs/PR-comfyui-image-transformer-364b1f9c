import math

import comfy


class ImageTransformerResizeToMaxPixels:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "image": ("IMAGE",),
                "max_pixels": ("INT", {"default": 1, "min": 1, "max": 999999999}),
                "vae_scale_factor": ("FLOAT", {"default": 0, "min": 0, "max": 16}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "resize_to_max_pixels"
    CATEGORY = "ImageTransformer"

    def resize_to_max_pixels(self, image, max_pixels, vae_scale_factor):
        _, height, width, _ = image.shape

        cur_pixels = height * width
        # Determine target size based on max_pixels constraint
        if cur_pixels > max_pixels:
            scale = math.sqrt(max_pixels / cur_pixels)
            target_w = max(1, int(width * scale))
            target_h = max(1, int(height * scale))
        else:
            target_w = int(width)
            target_h = int(height)

        # Adjust dimensions to be multiples of the VAE scale factor if provided
        try:
            factor = int(vae_scale_factor)
        except Exception:
            factor = 0
        if factor > 0:
            target_w = max(factor, (target_w // factor) * factor)
            target_h = max(factor, (target_h // factor) * factor)

        # If size remains unchanged, return original image
        if target_w == width and target_h == height:
            return (image,)

        samples_chw = image.movedim(-1, 1)
        resized_chw = comfy.utils.common_upscale(
            samples_chw, target_w, target_h, "lanczos", "disabled"
        )
        resized_nhwc = resized_chw.movedim(1, -1)

        return (resized_nhwc,)


NODE_CLASS_MAPPINGS = {
    "ImageTransformerResizeToMaxPixels": ImageTransformerResizeToMaxPixels,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "ImageTransformerResizeToMaxPixels": "Image Transformer - Resize to Max Pixels",
}
