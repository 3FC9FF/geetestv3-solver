import numpy as np
import requests, cv2


peace_order = []
base_order = "6_11_7_10_4_12_3_1_0_5_2_9_8".split("_")
for order_index in range(52):
    order_value = 2 * int(base_order[int(order_index % 26 / 2)]) + order_index % 2
    if int(order_index / 2) % 2 == 0:
        order_value += -1 if order_index % 2 else 1
    order_value += 26 if order_index < 26 else 0
    peace_order.append(order_value)


class SlideSolver:
    def __init__(self, puzzle_piece, background, full_background=None, ypos=None):
        self.background = self._read_image(background)
        self.full_background = self._read_image(full_background) if full_background is not None else None
        self.puzzle_piece = self._read_image(puzzle_piece)
        self.ypos = ypos

    @staticmethod
    def test():
        identifier = SlideSolver(
            background=SlideSolver.load_image("https://static.geetest.com/pictures/gt/e4e80483b/bg/0f6c0231c.webp"),
            full_background=SlideSolver.load_image("https://static.geetest.com/pictures/gt/e4e80483b/e4e80483b.webp"),
            puzzle_piece=SlideSolver.load_image("https://static.geetest.com/pictures/gt/e4e80483b/slice/0f6c0231c.png"),
        )
        result = identifier.find_puzzle_piece_position()
        print(f"Result: {result}")

    @staticmethod
    def load_image(url: str) -> np.ndarray:
        response = requests.get(url)
        return response.content

    @staticmethod
    def _read_image(image_source):
        """
        Read an image from a file or a requests response object.
        """
        if isinstance(image_source, bytes):
            return cv2.imdecode(np.frombuffer(image_source, np.uint8), cv2.IMREAD_ANYCOLOR)
        elif hasattr(image_source, 'read'):  # Checks if it's a file-like object
            return cv2.imdecode(np.frombuffer(image_source.read(), np.uint8), cv2.IMREAD_ANYCOLOR)
        else:
            raise TypeError("Invalid image source type. Must be bytes or a file-like object.")

    def unscramble(self, image):
        height = image.shape[0]
        half_height = int(height / 2)
        if image.ndim == 2:
            restored = np.zeros((height, 260), dtype=image.dtype)
        else:
            restored = np.zeros((height, 260, image.shape[2]), dtype=image.dtype)

        for index, value in enumerate(peace_order):
            source_x = value % 26 * 12 + 1
            source_y = half_height if value > 25 else 0
            target_x = index % 26 * 10
            target_y = half_height if index > 25 else 0
            restored[target_y:target_y + half_height, target_x:target_x + 10] = image[source_y:source_y + half_height, source_x:source_x + 10]
        return restored

    def find_puzzle_piece_position(self):
        """
        Find the matching position of a puzzle piece in a background image.
        """
        background = self.background
        if self.full_background is not None:
            background = self.unscramble(self.background)
            full_background = self.unscramble(self.full_background)
            diff = cv2.absdiff(full_background, background)
            gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY) if diff.ndim == 3 else diff
            _, mask = cv2.threshold(gray, 35, 255, cv2.THRESH_BINARY)
            kernel = np.ones((3, 3), np.uint8)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
            mask = cv2.dilate(mask, kernel, iterations=1)
            count, _, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
            candidates = []
            for label in range(1, count):
                x, y, w, h, area = stats[label]
                if 8 <= w <= 80 and 15 <= h <= 130 and area >= 80:
                    if self.ypos is None:
                        y_error = 0
                    else:
                        expected_center_y = self.ypos + self.puzzle_piece.shape[0] / 2
                        y_error = abs((y + h / 2) - expected_center_y)
                    candidates.append((y_error, -area, x, y, w, h))
            if candidates:
                candidates.sort()
                _, _, x, y, w, h = candidates[0]
                output = background.copy()
                cv2.rectangle(output, (x, y), (x + w, y + h), (0, 0, 255), 2)
                cv2.line(output, (x, 0), (x, output.shape[0]), (0, 255, 0), 1)
                # cv2.imwrite("output.png", output)
                return int(x)

        # Apply edge detection
        edge_puzzle_piece = cv2.Canny(self.puzzle_piece, 100, 200)
        edge_background = cv2.Canny(background, 100, 200)

        edge_puzzle_piece_rgb = cv2.cvtColor(edge_puzzle_piece, cv2.COLOR_GRAY2RGB)
        edge_background_rgb = cv2.cvtColor(edge_background, cv2.COLOR_GRAY2RGB)

        res = cv2.matchTemplate(edge_background_rgb, edge_puzzle_piece_rgb, cv2.TM_CCOEFF_NORMED)
        _, _, _, max_loc = cv2.minMaxLoc(res)
        top_left = max_loc
        h, w = edge_puzzle_piece.shape[:2]
        output = background.copy()
        cv2.rectangle(output, top_left, (top_left[0] + w, top_left[1] + h), (0, 0, 255), 2)
        cv2.line(output, (top_left[0], 0), (top_left[0], output.shape[0]), (0, 255, 0), 1)
        #cv2.imwrite("output.png", output)

        return top_left[0]
