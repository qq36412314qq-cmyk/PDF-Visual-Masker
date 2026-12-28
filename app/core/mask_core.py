import fitz
import re
from typing import Dict, List, Optional, Tuple
from app.config.constants import DEFAULT_MOSAIC_SIZE, DEFAULT_BLUR_STRENGTH
from app.utils.image_utils import apply_gaussian_blur, apply_mosaic, pil_to_cv2, cv2_to_pil
import io
from PIL import Image
import logging

logger = logging.getLogger("pdf_masker")


def apply_mask_to_page(page: fitz.Page, rule: Dict, use_ocr: bool = False,
                       ocr_texts: Optional[List[Dict]] = None, page_num: int = 1):
    logger.info(f"[MaskCore] Processing page {page_num}")
    logger.info(f"[MaskCore] Rule: {rule}")
    
    mask_type = rule.get("mask_type", "block")
    regions = _get_regions_for_page(rule, page_num)
    logger.info(f"[MaskCore] Regions for page {page_num}: {regions}")
    
    use_prefix = rule.get("use_prefix_mask", False)
    use_regex = rule.get("use_regex_mask", False)
    logger.info(f"[MaskCore] use_prefix={use_prefix}, use_regex={use_regex}")
    
    # ===== 第 1 步：应用文本规则（前缀和正则，互不影响） =====
    if use_prefix or use_regex:
        logger.info(f"[MaskCore] Applying text-based masking (prefix={use_prefix}, regex={use_regex})")
        
        # 获取所有前缀和正则表达式
        prefixes = _get_rule_prefixes(rule)
        regex_patterns = _get_rule_regex_patterns(rule)
        
        logger.info(f"[MaskCore] Prefixes: {prefixes}")
        logger.info(f"[MaskCore] Regex patterns: {regex_patterns}")
        
        if use_ocr and ocr_texts:
            logger.info(f"[MaskCore] Using OCR mode with {len(ocr_texts)} text items")
            _apply_text_mask_by_ocr(page, rule, ocr_texts, prefixes, regex_patterns)
        else:
            logger.info("[MaskCore] Using text extraction mode")
            _apply_text_mask_by_extract(page, rule, prefixes, regex_patterns)
    else:
        logger.info("[MaskCore] No text-based masking to apply")
    
    # ===== 第 2 步：应用区域脱敏（鼠标划选，独立执行，按 mask_type 处理） =====
    # 如果启用了文本脱敏（前缀或正则），且找到了匹配，可能不需要再应用区域脱敏
    # 避免重复脱敏导致重叠
    has_text_match = False
    if use_prefix or use_regex:
        # 检查是否有实际的文本匹配发生
        # 通过日志记录可以知道，但为了简化，我们检查是否启用了文本脱敏且有前缀/正则
        # 如果启用了文本脱敏，且页面上有匹配的前缀或正则，我们跳过区域脱敏
        # 这样可以避免在同一位置重复脱敏
        prefixes = _get_rule_prefixes(rule)
        regex_patterns = _get_rule_regex_patterns(rule)
        if (prefixes and len(prefixes) > 0) or (regex_patterns and len(regex_patterns) > 0):
            has_text_match = True
    
    # 只有当没有启用文本脱敏，或者虽然启用了但没有匹配时，才应用区域脱敏
    if regions and not has_text_match:
        logger.info(f"[MaskCore] Applying region-based masking (type={mask_type}): {len(regions)} regions")
        for region in regions:
            x1, y1, x2, y2 = region.get("x1"), region.get("y1"), region.get("x2"), region.get("y2")
            if None not in (x1, y1, x2, y2):
                rect = fitz.Rect(x1, y1, x2, y2)
                logger.info(f"[MaskCore] Applying {mask_type} mask to region: ({x1:.1f}, {y1:.1f}) - ({x2:.1f}, {y2:.1f})")
                if mask_type == "block":
                    _apply_block_mask(page, rect)
                elif mask_type == "blur":
                    strength = rule.get("blur_strength", DEFAULT_BLUR_STRENGTH)
                    _apply_image_mask(page, rect, "blur", strength)
                elif mask_type == "mosaic":
                    size = rule.get("mosaic_size", DEFAULT_MOSAIC_SIZE)
                    _apply_image_mask(page, rect, "mosaic", size)
    elif has_text_match:
        logger.info("[MaskCore] Skipping region-based masking because text masking is enabled and has patterns")
    else:
        logger.info("[MaskCore] No regions to mask")


def _get_rule_prefixes(rule: Dict) -> List[str]:
    """获取规则的所有前缀"""
    prefixes = []
    # 新格式：多前缀列表
    if "match_prefixes" in rule and rule["match_prefixes"]:
        prefixes.extend(rule["match_prefixes"])
    # 旧格式：单前缀
    elif "match_prefix" in rule and rule["match_prefix"]:
        prefixes.append(rule["match_prefix"])
    return [p for p in prefixes if p.strip()]


def _get_rule_regex_patterns(rule: Dict) -> List[str]:
    """获取规则的所有正则表达式"""
    patterns = []
    # 新格式：多正则列表
    if "regex_patterns" in rule and rule["regex_patterns"]:
        patterns.extend(rule["regex_patterns"])
    # 旧格式：单正则
    elif "regex_pattern" in rule and rule["regex_pattern"]:
        patterns.append(rule["regex_pattern"])
    return [p for p in patterns if p.strip()]


def _get_regions_for_page(rule: Dict, page_num: int) -> List[Dict]:
    page_regions_dict = rule.get("page_regions", {})
    regions = []
    
    logger.info(f"[MaskCore] Checking page {page_num} against page_regions keys: {list(page_regions_dict.keys())}")
    
    for range_key, page_regions_list in page_regions_dict.items():
        pages = _parse_page_range_key(range_key)
        logger.info(f"[MaskCore] Range key '{range_key}' covers pages: {pages}")
        if page_num in pages:
            regions.extend(page_regions_list)
            logger.info(f"[MaskCore] Page {page_num} matches range '{range_key}', added regions")
    
    logger.info(f"[MaskCore] Total regions for page {page_num}: {len(regions)}")
    return regions


def _parse_page_range_key(range_key: str) -> List[int]:
    result = []
    range_key = str(range_key).strip()
    if '-' in range_key:
        try:
            parts = range_key.split('-')
            if len(parts) == 2:
                start = int(parts[0].strip())
                end = int(parts[1].strip())
                result.extend(range(start, end + 1))
        except Exception as e:
            logger.warning(f"[MaskCore] Failed to parse page range '{range_key}': {e}")
            pass
    else:
        try:
            page = int(range_key)
            result.append(page)
        except Exception as e:
            logger.warning(f"[MaskCore] Failed to parse page number '{range_key}': {e}")
            pass
    return result


def _apply_block_mask(page: fitz.Page, rect: fitz.Rect):
    page.draw_rect(rect, color=(0, 0, 0), fill=(0, 0, 0))


def _apply_image_mask(page: fitz.Page, rect: fitz.Rect, mode: str, param: int):
    zoom = 2
    mat = fitz.Matrix(zoom, zoom)
    
    # 先获取该区域的原始图像（未被修改过的）
    # 为了避免重叠，我们先画一个纯色块覆盖，然后在其上应用图像
    # 这样可以避免多次修改导致的重叠问题
    
    if mode == "block":
        # 对于黑色块，直接绘制即可
        page.draw_rect(rect, color=(0, 0, 0), fill=(0, 0, 0))
    else:
        # 对于模糊和马赛克，先获取原始图像再处理
        pix = page.get_pixmap(matrix=mat, clip=rect)
        img = Image.open(io.BytesIO(pix.tobytes("png")))
        cv_img = pil_to_cv2(img)
        
        if mode == "blur":
            processed = apply_gaussian_blur(cv_img, param)
        else:
            processed = apply_mosaic(cv_img, param)
        
        processed_img = cv2_to_pil(processed)
        img_bytes = io.BytesIO()
        processed_img.save(img_bytes, format="PNG")
        img_bytes.seek(0)
        
        # 先清除该区域（用白色覆盖，确保没有残留）
        page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
        # 然后插入处理后的图像
        page.insert_image(rect, stream=img_bytes.read())


def _apply_text_mask_by_extract(page: fitz.Page, rule: Dict, prefixes: List[str], regex_patterns: List[str]):
    mask_length = rule.get("mask_length", 0)
    
    logger.info(f"[MaskCore] _apply_text_mask_by_extract - prefixes={prefixes}, regex_patterns={regex_patterns}")
    
    # 应用所有前缀匹配
    for prefix in prefixes:
        logger.info(f"[MaskCore] Starting prefix masking - prefix='{prefix}', mask_length={mask_length}")
        _mask_prefix_text_blocks(page, prefix, mask_length)
    
    # 应用所有正则匹配
    for pattern in regex_patterns:
        logger.info(f"[MaskCore] Starting regex masking - pattern='{pattern}'")
        _mask_regex_text(page, pattern)


def _apply_text_mask_by_ocr(page: fitz.Page, rule: Dict, ocr_texts: List[Dict], 
                            prefixes: List[str], regex_patterns: List[str]):
    mask_length = rule.get("mask_length", 0)
    
    logger.info(f"[MaskCore] _apply_text_mask_by_ocr - prefixes={prefixes}, regex_patterns={regex_patterns}")
    logger.info(f"[MaskCore] OCR texts count: {len(ocr_texts)}")
    
    # 应用所有前缀匹配
    for prefix in prefixes:
        logger.info(f"[MaskCore] OCR prefix masking - prefix='{prefix}', mask_length={mask_length}")
        _mask_prefix_ocr_texts(page, ocr_texts, prefix, mask_length)
    
    # 应用所有正则匹配
    for pattern in regex_patterns:
        logger.info(f"[MaskCore] OCR regex masking - pattern='{pattern}'")
        _mask_regex_ocr_texts(page, ocr_texts, pattern)


def _mask_prefix_ocr_texts(page: fitz.Page, ocr_texts: List[Dict], prefix: str, mask_length: int):
    matched_count = 0
    for text_item in ocr_texts:
        text = text_item.get("text", "")
        logger.info(f"[MaskCore] OCR text: '{text}'")
        if prefix in text:
            matched_count += 1
            logger.info(f"[MaskCore] Prefix '{prefix}' found in '{text}'")
            rect_data = text_item.get("rect")
            if rect_data:
                x0, y0, x2, y2 = rect_data[0], rect_data[1], rect_data[2], rect_data[3]
                prefix_pos = text.find(prefix)
                text_width = x2 - x0
                
                if mask_length > 0 and len(text) > prefix_pos + len(prefix):
                    masked_chars = min(mask_length, len(text) - prefix_pos - len(prefix))
                    x_start_offset = text_width * (prefix_pos + len(prefix)) / len(text)
                    x_end_offset = x_start_offset + text_width * masked_chars / len(text)
                    rect = fitz.Rect(x0 + x_start_offset, y0, x0 + x_end_offset, y2)
                else:
                    x_start_offset = text_width * (prefix_pos + len(prefix)) / len(text)
                    rect = fitz.Rect(x0 + x_start_offset, y0, x2, y2)
                logger.info(f"[MaskCore] Applying block mask to OCR text at {rect}")
                _apply_block_mask(page, rect)
    logger.info(f"[MaskCore] OCR prefix matched {matched_count} text items")


def _mask_regex_ocr_texts(page: fitz.Page, ocr_texts: List[Dict], pattern: str):
    try:
        regex = re.compile(pattern)
        matched_count = 0
        for text_item in ocr_texts:
            text = text_item.get("text", "")
            logger.info(f"[MaskCore] Checking OCR text: '{text}'")
            if regex.search(text):
                matched_count += 1
                logger.info(f"[MaskCore] Regex match found in '{text}'")
                rect_data = text_item.get("rect")
                if rect_data:
                    logger.info(f"[MaskCore] Applying block mask to regex match at {rect_data}")
                    _apply_block_mask(page, fitz.Rect(rect_data))
        logger.info(f"[MaskCore] OCR regex matched {matched_count} text items")
    except Exception as e:
        logger.error(f"[MaskCore] Regex error: {e}")


def _mask_prefix_text_blocks(page: fitz.Page, prefix: str, mask_length: int):
    logger.info(f"[MaskCore] Extracting text blocks from page")
    blocks = page.get_text("blocks")
    logger.info(f"[MaskCore] Total blocks extracted: {len(blocks)}")
    
    matched_count = 0
    for block in blocks:
        if len(block) >= 4:
            x0, y0, x1, y1, text = block[0], block[1], block[2], block[3], block[4]
            text = text.strip()
            if text:
                logger.info(f"[MaskCore] Checking block text: '{text}' for prefix '{prefix}'")
                
                if prefix in text:
                    matched_count += 1
                    logger.info(f"[MaskCore] MATCHED! Block contains prefix '{prefix}' in text '{text}'")
                    
                    prefix_pos = text.find(prefix)
                    total_len = len(text)
                    text_width = x1 - x0
                    
                    if mask_length > 0 and total_len > prefix_pos + len(prefix):
                        masked_chars = min(mask_length, total_len - prefix_pos - len(prefix))
                        x_start_offset = text_width * (prefix_pos + len(prefix)) / total_len
                        x_end_offset = x_start_offset + text_width * masked_chars / total_len
                        
                        rect = fitz.Rect(x0 + x_start_offset, y0, x0 + x_end_offset, y1)
                        logger.info(f"[MaskCore] Partial mask: prefix_pos={prefix_pos}, masked_chars={masked_chars}, total_len={total_len}")
                        logger.info(f"[MaskCore] Mask rect: ({rect.x0:.1f}, {rect.y0:.1f}) - ({rect.x1:.1f}, {rect.y1:.1f})")
                    else:
                        x_start_offset = text_width * (prefix_pos + len(prefix)) / total_len
                        rect = fitz.Rect(x0 + x_start_offset, y0, x1, y1)
                        logger.info(f"[MaskCore] Full mask after prefix: prefix='{prefix}' will be preserved")
                    
                    logger.info(f"[MaskCore] Applying block mask to rect: ({rect.x0:.1f}, {rect.y0:.1f}) - ({rect.x1:.1f}, {rect.y1:.1f})")
                    _apply_block_mask(page, rect)
                else:
                    logger.info(f"[MaskCore] No match for prefix '{prefix}' in block '{text}'")
    
    logger.info(f"[MaskCore] Prefix masking completed. Total matched: {matched_count}")


def _mask_regex_text(page: fitz.Page, pattern: str):
    logger.info(f"[MaskCore] Extracting words for regex matching")
    words = page.get_text("words")
    logger.info(f"[MaskCore] Total words extracted: {len(words)}")
    
    try:
        regex = re.compile(pattern)
        logger.info(f"[MaskCore] Regex compiled successfully: {pattern}")
        
        matched_count = 0
        for word in words:
            x0, y0, x1, y1, text = word[:5]
            logger.info(f"[MaskCore] Checking word: '{text}' against pattern '{pattern}'")
            
            if regex.search(text):
                matched_count += 1
                logger.info(f"[MaskCore] MATCHED! Word '{text}' matches pattern '{pattern}'")
                rect = fitz.Rect(x0, y0, x1, y1)
                logger.info(f"[MaskCore] Applying block mask to rect: ({rect.x0:.1f}, {rect.y0:.1f}) - ({rect.x1:.1f}, {rect.y1:.1f})")
                _apply_block_mask(page, rect)
            else:
                logger.info(f"[MaskCore] No regex match for '{text}'")
        
        logger.info(f"[MaskCore] Regex masking completed. Total matched: {matched_count}")
    except Exception as e:
        logger.error(f"[MaskCore] Regex error: {e}")
