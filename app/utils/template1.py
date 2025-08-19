from PIL import Image, ImageDraw, ImageFont
import asyncio
import os
from typing import Dict

def create_rounded_corners(image, radius):
    """Returns a new image with rounded corners."""
    rounded_mask = Image.new('L', image.size, 0)
    draw = ImageDraw.Draw(rounded_mask)
    draw.rounded_rectangle([0, 0, *image.size], radius=radius, fill=255)
    
    rounded_image = Image.new('RGBA', image.size)
    rounded_image.paste(image, (0, 0), mask=rounded_mask)
    return rounded_image

def draw_header_text(draw, img_width, font_path):
    line1 = "Unlock Daily Cricket Insights:"
    line2 = "Subscribe Now!"

    header_top = 180   # less top padding
    header_bottom = 300
    header_area_height = header_bottom - header_top

    font_size = 60
    font1 = ImageFont.truetype(font_path, font_size)
    font2 = ImageFont.truetype(font_path, 40)

    # Get text sizes
    bbox1 = draw.textbbox((0, 0), line1, font=font1)
    bbox2 = draw.textbbox((0, 0), line2, font=font2)

    line1_width = bbox1[2] - bbox1[0]
    line1_height = bbox1[3] - bbox1[1]

    line2_width = bbox2[2] - bbox2[0]
    line2_height = bbox2[3] - bbox2[1]

    # Define spacing and padding
    line_spacing = 25
    padding_x = 25
    padding_y_top = 10
    padding_y_bottom = 20
    corner_radius = 20

    total_text_height = line1_height + line_spacing + line2_height + padding_y_top + padding_y_bottom
    y = header_top + (header_area_height - total_text_height) // 2

    # Line 1 (Yellow)
    x1 = (img_width - line1_width) // 2
    draw.text((x1, y), line1, font=font1, fill=(255, 255, 0, 255))
    y += line1_height + line_spacing

    # Line 2 (Subscribe Now!) with background
    x2 = (img_width - line2_width) // 2

    bg_x0 = x2 - padding_x
    bg_y0 = y - padding_y_top
    bg_x1 = x2 + line2_width + padding_x
    bg_y1 = y + line2_height + padding_y_bottom + 15

    # Draw rounded rectangle manually
    draw.rounded_rectangle([bg_x0, bg_y0, bg_x1, bg_y1], radius=corner_radius, fill=(255, 0, 0, 255))
    draw.text((x2, y), line2, font=font2, fill=(255, 255, 255, 255))

def wrap_text_by_width(draw, text, font, max_width):
    """Wraps text into lines that fit within a given pixel width, respecting newlines."""
    lines = []
    paragraphs = text.split('\n')

    for para in paragraphs:
        words = para.split()
        current_line = ""
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
        lines.append("")

    if lines and lines[-1] == "":
        lines.pop()
    return lines

def add_text_to_image(
    img,
    text,
    text_area_width,
    text_area_start_height,
    text_area_end_height,
    padding_x,
    padding_y,
    font_path,
    max_font_size=60,
    line_spacing=10,
    corner_radius=20
):
    """Draw wrapped black text with smart white rounded background blocks."""
    if not text.strip():
        return

    draw = ImageDraw.Draw(img)
    draw_header_text(draw, img.width, font_path)
    text_area_height = text_area_end_height - text_area_start_height
    available_width = text_area_width - 2 * padding_x
    available_height = text_area_height - 2 * padding_y

    font_size = max_font_size
    while font_size > 1:
        font = ImageFont.truetype(font_path, font_size)
        wrapped_text = wrap_text_by_width(draw, text, font, available_width)
        line_heights = [
            draw.textbbox((0, 0), line, font=font)[3] - draw.textbbox((0, 0), line, font=font)[1]
            for line in wrapped_text
        ]
        total_text_height = sum(line_heights) + line_spacing * (len(wrapped_text) - 1)
        total_block_height = total_text_height + padding_y  # Only top line gets top padding

        if total_block_height <= available_height:
            break
        font_size -= 1

    y = text_area_start_height + (text_area_height - total_block_height) // 2 + padding_y
    num_lines = len(wrapped_text)

    for i, line in enumerate(wrapped_text):
        line_height = line_heights[i]
        line_width = draw.textbbox((0, 0), line, font=font)[2]

        top_pad = padding_y if i == 0 else 20
        bottom_pad = 30

        bg_x0 = (img.width - line_width) // 2 - padding_x
        bg_y0 = y - top_pad
        bg_x1 = bg_x0 + line_width + 2 * padding_x
        bg_y1 = y + line_height + bottom_pad

        round_top = False
        round_bottom = False

        if i == 0:
            round_top = True

        if i == num_lines - 1:
            round_bottom = True
            if i > 0:
                prev_width = draw.textbbox((0, 0), wrapped_text[i - 1], font=font)[2]
                if line_width > prev_width:
                    round_top = True
        else:
            next_width = draw.textbbox((0, 0), wrapped_text[i + 1], font=font)[2] + 5
            if next_width < line_width:
                round_bottom = True
            if i > 0:
                prev_width = draw.textbbox((0, 0), wrapped_text[i - 1], font=font)[2]
                if line_width > prev_width:
                    round_top = True

        # Draw background
        bg = Image.new("RGBA", img.size, (0, 0, 0, 0))
        bg_draw = ImageDraw.Draw(bg)
        draw_rounded_rect_partial(bg_draw, [bg_x0, bg_y0, bg_x1, bg_y1], radius=corner_radius,
                                  top=round_top, bottom=round_bottom)
        img.alpha_composite(bg)

        draw.text(((img.width - line_width) // 2, y), line, font=font, fill=(0, 0, 0, 255))
        y += line_height + bottom_pad

def draw_rounded_rect_partial(draw, box, radius, top=False, bottom=False, fill=(255, 255, 255, 255)):
    x0, y0, x1, y1 = box

    if top and bottom:
        # Rounded top and bottom
        draw.rectangle([x0 + radius, y0, x1 - radius, y1], fill=fill)
        draw.rectangle([x0, y0 + radius, x1, y1 - radius], fill=fill)
        # Top corners
        draw.pieslice([x0, y0, x0 + 2 * radius, y0 + 2 * radius], 180, 270, fill=fill)
        draw.pieslice([x1 - 2 * radius, y0, x1, y0 + 2 * radius], 270, 360, fill=fill)
        # Bottom corners
        draw.pieslice([x0, y1 - 2 * radius, x0 + 2 * radius, y1], 90, 180, fill=fill)
        draw.pieslice([x1 - 2 * radius, y1 - 2 * radius, x1, y1], 0, 90, fill=fill)

    elif top:
        draw.rectangle([x0 + radius, y0, x1 - radius, y0 + radius], fill=fill)
        draw.rectangle([x0, y0 + radius, x1, y1], fill=fill)
        draw.pieslice([x0, y0, x0 + 2 * radius, y0 + 2 * radius], 180, 270, fill=fill)
        draw.pieslice([x1 - 2 * radius, y0, x1, y0 + 2 * radius], 270, 360, fill=fill)

    elif bottom:
        draw.rectangle([x0 + radius, y0, x1 - radius, y1], fill=fill)
        draw.rectangle([x0, y0, x1, y1 - radius], fill=fill)
        draw.pieslice([x0, y1 - 2 * radius, x0 + 2 * radius, y1], 90, 180, fill=fill)
        draw.pieslice([x1 - 2 * radius, y1 - 2 * radius, x1, y1], 0, 90, fill=fill)

    else:
        draw.rectangle([x0, y0, x1, y1], fill=fill)


def wrap_text_by_width(draw, text, font, max_width):
    """Wraps text to fit width; preserves intentional newlines but skips empty lines."""
    lines = []
    paragraphs = text.split('\n')

    for para in paragraphs:
        para = para.strip()
        if not para:
            continue  # skip empty paragraphs

        words = para.split()
        current_line = ""

        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            if draw.textbbox((0, 0), test_line, font=font)[2] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word

        if current_line:
            lines.append(current_line)

    return lines


def generate_final_image(input_path, text, output_path,
                         image_pos=(25, 801), canvas_size=(1080, 1920),
                         corner_radius=50, font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
    """Combines all features: rounded image, black pad, and text."""
    # Load image and apply rounded corners
    original = Image.open(input_path).convert("RGBA")
    rounded = create_rounded_corners(original, radius=corner_radius)

    # Create black background canvas
    canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 255))
    canvas.paste(rounded, image_pos, mask=rounded)

    # Add text
    add_text_to_image(
    canvas,
    text,
    text_area_width=1080,
    text_area_start_height=310,
    text_area_end_height=780,
    padding_x=40,
    padding_y=20,
    font_path="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    max_font_size=60,
    line_spacing=15
    )

    # Save final output
    canvas.save(output_path)

# 🔧 Example usage
#generate_final_image(
#    input_path="input.png",
#    text="Gambhir selecting Indian playing 11 every match.",
#    output_path="output.png"
#)

async def process1(file_path: str, text: str) -> Dict[str, str]:
    try:
        print(f"Processing file: {file_path} with text: {text}")

        filename = os.path.basename(file_path)
        output_dir = "/root/boopalan/youtube/static/workspace"
        os.makedirs(output_dir, exist_ok=True)

        output_path = os.path.join(output_dir, f"processed_{filename}")

        # Call your image generator
        await asyncio.to_thread(
            generate_final_image,
            input_path=file_path,
            text=text,
            output_path=output_path
        )

        print(f"Image successfully processed and saved to: {output_path}")
        return {
            "status": "success",
            "message": "Image processed successfully",
            "output_path": f"static/workspace/processed_{filename}"
        }

    except Exception as e:
        print(f"Error in process1: {e}")
        return {
            "status": "error",
            "message": str(e)
        }

