import sys
import re
import os
import subprocess
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtCore import QSize, Qt, QUrl
from PyQt5.QtWidgets import QApplication, QWidget, QTextEdit, QVBoxLayout, QPushButton, QHBoxLayout, QFrame, QLabel, QComboBox, QScrollArea, QGridLayout, QMessageBox
from PyQt5.QtGui import QIcon, QPixmap, QFont, QColor, QPainter, QDesktopServices, QClipboard
from search import search_products

# comentarii de interes :: 347, 382

class ProductCard(QFrame):
    """Product card widget displaying product image, name, price, color, and sizes"""
    def __init__(self, product):
        super().__init__()
        self.product = product
        
        self.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
            }
            QFrame:hover {
                background-color: rgba(45, 27, 78, 0.4); /* Dark purple with 40% opacity for hover feedback */
                border-radius: 10px;
            }
        """)
        self.setCursor(Qt.PointingHandCursor)
        
        # Make entire card clickable to open product link
        product_link = product.get('link', '')
        if product_link:
            def mouse_press_event(event):
                # Check if running in WSL
                is_wsl = os.path.exists('/proc/version') and 'microsoft' in open('/proc/version').read().lower()
                
                if is_wsl:
                    # Running in WSL - use Windows command to open browser
                    try:
                        # Use cmd.exe to open URL in Windows default browser
                        subprocess.run(['cmd.exe', '/c', 'start', '', product_link], check=True, shell=False)
                    except Exception as e:
                        # Fallback: copy to clipboard
                        clipboard = QApplication.clipboard()
                        clipboard.setText(product_link)
                        
                        msg = QMessageBox()
                        msg.setWindowTitle("Link Copied")
                        msg.setText(f"Link copied to clipboard!\n\n{product_link}\n\nPaste it in your browser to open.")
                        msg.setStandardButtons(QMessageBox.Ok)
                        msg.exec_()
                        print(f"\nLink: {product_link}")
                        print("Link has been copied to clipboard!")
                else:
                    # Not WSL - try normal method
                    url = QUrl(product_link)
                    if not QDesktopServices.openUrl(url):
                        # If opening fails, copy link to clipboard and show message
                        clipboard = QApplication.clipboard()
                        clipboard.setText(product_link)
                        
                        msg = QMessageBox()
                        msg.setWindowTitle("Link Copied")
                        msg.setText(f"Link copied to clipboard!\n\n{product_link}\n\nPaste it in your browser to open.")
                        msg.setStandardButtons(QMessageBox.Ok)
                        msg.exec_()
                        print(f"\nLink: {product_link}")
                        print("Link has been copied to clipboard!")
                
                QFrame.mousePressEvent(self, event)
            
            self.mousePressEvent = mouse_press_event
        
        layout = QVBoxLayout(self)
        # Reduced margins to make the surrounding box tighter (set to 0 in previous step)
        layout.setContentsMargins(0, 0, 0, 0) 
        # Reduced spacing between elements (set to 8 in previous step)
        layout.setSpacing(8) 
        
        # Product image
        image_label = QLabel()
        # MODIFIED: Image size increased for bigger pictures (450x550)
        placeholder_pixmap = self.generate_placeholder_image(product.get('color', 'White'), 450, 550)
        image_label.setPixmap(placeholder_pixmap)
        image_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(image_label)
        
        # Product name - centered
        name_label = QLabel(product['name'])
        name_label.setStyleSheet("color: #F8E6FF; font-weight: bold; font-size: 14pt;")
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setWordWrap(True)
        layout.addWidget(name_label)
        
        details_layout = QHBoxLayout()
        # Reduced spacing in the detail row (set to 5 in previous step)
        details_layout.setSpacing(5)
        details_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left column: Price and Producer
        left_column = QVBoxLayout()
        left_column.setSpacing(8)
        left_column.setContentsMargins(0, 0, 0, 0)
        
        # Handle price - can be number or string
        price_text = product.get('price', 'N/A')
        if isinstance(price_text, (int, float)):
            price_display = f"Price: ${price_text:.2f}"
        else:
            price_display = f"Price: {price_text}"
        
        price_label = QLabel(price_display)
        price_label.setStyleSheet("color: #9d5bbf; font-weight: bold; font-size: 12pt;")
        price_label.setAlignment(Qt.AlignCenter)
        
        producer_label = QLabel(f"Site: {product.get('producer', 'Unknown')}")
        producer_label.setStyleSheet("color: #b58edb; font-weight: bold; font-size: 11pt;")
        producer_label.setAlignment(Qt.AlignCenter)
        producer_label.setWordWrap(True)
        
        left_column.addWidget(price_label)
        left_column.addWidget(producer_label)
        
        # Right column: Color and Sizes/Score
        right_column = QVBoxLayout()
        right_column.setSpacing(8)
        right_column.setContentsMargins(0, 0, 0, 0)
        
        color_themed = self.get_themed_color(product.get('color', 'White'))
        color_label = QLabel(f"Color: {product.get('color', 'N/A')}")
        color_label.setStyleSheet(f"color: {color_themed}; font-weight: bold; font-size: 11pt;")
        color_label.setAlignment(Qt.AlignCenter)
        
        # Show sizes if available, otherwise show score
        if product.get('sizes') and product['sizes'] != ['N/A']:
            sizes_text = f"Sizes: {', '.join(product['sizes'])}"
            sizes_label = QLabel(sizes_text)
            sizes_label.setStyleSheet("color: #a878e6; font-weight: bold; font-size: 11pt;") 
        elif product.get('scor'):
            sizes_text = f"Score: {product['scor']}/100"
            sizes_label = QLabel(sizes_text)
            sizes_label.setStyleSheet("color: #a878e6; font-weight: bold; font-size: 11pt;")
        else:
            sizes_label = QLabel("")
        
        sizes_label.setAlignment(Qt.AlignCenter)
        sizes_label.setWordWrap(True)
        
        right_column.addWidget(color_label)
        right_column.addWidget(sizes_label)
        
        # Add stretches before and after columns to keep them centered and compact
        details_layout.addStretch()
        details_layout.addLayout(left_column)
        details_layout.addSpacing(5) 
        details_layout.addLayout(right_column)
        details_layout.addStretch()
        
        layout.addLayout(details_layout)
        
        layout.addStretch()

    def get_themed_color(self, color_name):
        """Map product colors to highly contrasted variants while maintaining theme feel"""
        themed_color_map = {
            "White": "#f0e6ff",       # Very light lavender
            "Blue": "#7ba7d8",        # Brighter blue-teal
            "Black": "#6b6b6b",       # Dark gray (looks black but visible on dark background)
            "Red": "#ff6b7a",         # Bright vibrant red
            "Green": "#7db89a",       # Brighter sage-green
            "Pink": "#f0a8d8"         # Bright hot pink (distinctly different from red)
        }
        return themed_color_map.get(color_name, "#c9a3e6")

    def generate_placeholder_image(self, color_name, width, height):
        """Generate a colored placeholder image based on product color"""
        color_map = {
            "White": "#E8E8E8",
            "Blue": "#4A90E2",
            "Black": "#2D2D2D",
            "Red": "#E74C3C",
            "Green": "#27AE60",
            "Pink": "#E91E63"
        }
        
        color = color_map.get(color_name, "#7b3fa3")
        pixmap = QPixmap(width, height)
        pixmap.fill(QColor(color))
        
        return pixmap

class main_window(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # Set window title and properties
        self.setWindowTitle("Fabulous")
        
        # Set window frame color to match theme
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1a1a2e, stop:1 #16213e);
            }
        """)
        
        # Set dark palette for window frame
        palette = QtGui.QPalette()
        palette.setColor(QtGui.QPalette.Window, QColor(26, 26, 46))  # #1a1a2e
        palette.setColor(QtGui.QPalette.WindowText, QColor(248, 230, 255))  # #F8E6FF
        self.setPalette(palette)
        
        self.showMaximized()
        
        self.layoutVertical = QVBoxLayout()
        self.layoutVertical.setContentsMargins(30, 30, 30, 40)
        self.layoutVertical.setSpacing(20)
        self.setLayout(self.layoutVertical)
        
        self.results_scroll = QScrollArea()
        self.results_scroll.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollBar:vertical {
                background: transparent;
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                /* Gradient for scrollbar handle */
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #4a2c7a, stop:1 #7b3fa3); 
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #9d5bbf;
            }
        """)
        
        self.results_scroll.setWidgetResizable(True)
        self.results_scroll.setVisible(False)
        self.results_scroll.setMinimumHeight(1050)
        
        self.results_container = QWidget()
        self.results_layout = QGridLayout(self.results_container)
        # MODIFIED: Reduced spacing between cards to minimize gap
        self.results_layout.setSpacing(5) 
        self.results_layout.setContentsMargins(10, 10, 10, 10)
        self.results_layout.setColumnStretch(0, 1)
        self.results_layout.setColumnStretch(1, 1)
        self.results_layout.setColumnStretch(2, 1)
        self.results_scroll.setWidget(self.results_container)
        
        # Progress text area for intermediary search results
        self.progress_text = QTextEdit()
        self.progress_text.setReadOnly(True)
        self.progress_text.setVisible(False)
        self.progress_text.setMinimumHeight(1200)
        self.progress_text.setMaximumHeight(1200)
        self.progress_text.setStyleSheet("""
            QTextEdit {
                background-color: #2d1b4e;
                border: 2px solid #4a2c7a;
                border-radius: 10px;
                color: #F8E6FF;
                font-size: 11pt;
                font-family: 'Consolas', 'Courier New', monospace;
                padding: 10px;
            }
        """)
        
        self.layoutVertical.addStretch()
        self.layoutVertical.addWidget(self.progress_text)
        self.layoutVertical.addWidget(self.results_scroll)
        
        # Container for text input with send button at bottom
        self.input_container = QWidget()
        self.input_container.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        self.input_container.setStyleSheet("""
            QWidget {
                background-color: #2d1b4e;
                border: 2px solid #4a2c7a;
                border-radius: 15px;
            }
        """)
        self.input_container_layout = QVBoxLayout(self.input_container)
        self.input_container_layout.setContentsMargins(15, 15, 15, 10)
        self.input_container_layout.setSpacing(10)
        
        # Enhanced text input with modern styling
        self.prompt = QTextEdit()
        self.prompt.setMinimumHeight(130)
        self.prompt.setMaximumHeight(150)
        self.prompt.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.prompt.setPlaceholderText("Cauta un produs...")
        self.prompt.setAlignment(Qt.AlignCenter)
        self.prompt.setStyleSheet("""
            QTextEdit {
                background-color: transparent;
                border: none;
                font-size: 18pt;
                color: #F8E6FF;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QTextEdit:focus {
                background-color: transparent;
            }
            QScrollBar:vertical {
                background: transparent;
                width: 12px;
                border-radius: 6px;
                margin: 0;
            }
            QScrollBar::handle:vertical {
                background: #7b3fa3;
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #9d5bbf;
            }
        """)
        
        # Handle alignment: center when empty (showing placeholder), left when typing
        def on_text_changed():
            if self.prompt.toPlainText().strip() == "":
                # Only center if not focused, otherwise keep left alignment
                if not self.prompt.hasFocus():
                    self.prompt.setAlignment(Qt.AlignCenter)
            else:
                self.prompt.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        
        self.prompt.textChanged.connect(on_text_changed)
        
        # Handle Enter key to trigger search (Ctrl+Enter or Shift+Enter)
        original_key_press = self.prompt.keyPressEvent
        def key_press_handler(event):
            if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
                if event.modifiers() & Qt.ControlModifier or event.modifiers() & Qt.ShiftModifier:
                    # Ctrl+Enter or Shift+Enter triggers search
                    self.take_user_input()
                    event.accept()
                    return
            # Allow normal text editing for regular Enter
            original_key_press(event)
        
        self.prompt.keyPressEvent = key_press_handler
        
        # Bottom controls bar with only send button
        self.bottom_controls = QHBoxLayout()
        self.bottom_controls.setSpacing(15)
        self.bottom_controls.setContentsMargins(0, 0, 0, 0)
        
        # Spacer to push send button to the right
        self.bottom_controls.addStretch()
        
        # Enhanced send button with hover effects - positioned at bottom right
        self.send_button = QPushButton()
        self.send_button.setCursor(Qt.PointingHandCursor)
        self.send_button.setFixedSize(40, 40)
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                outline: none;
                border-radius: 10px;
                padding: 5px;
                color: #7b3fa3;
            }
            QPushButton:hover {
                background-color: rgba(123, 63, 163, 0.2);
                color: #9d5bbf;
            }
            QPushButton:pressed {
                background-color: rgba(123, 63, 163, 0.4);
                color: #b8a1d1;
            }
        """)
        self.send_button.setText("→")
        self.send_button.setFont(QFont("Arial", 20, QFont.Bold))
        
        self.bottom_controls.addWidget(self.send_button)
        
        # Add widgets to container
        self.input_container_layout.addWidget(self.prompt)
        self.input_container_layout.addLayout(self.bottom_controls)
        
        # Update container border on focus and set cursor to left
        def focus_in_handler(e):
            self.input_container.setStyleSheet("""
                QWidget {
                    background-color: #352854;
                    border: 2px solid #7b3fa3;
                    border-radius: 15px;
                }
            """)
            # Set alignment to left immediately when focused
            self.prompt.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            # Use timer to ensure cursor position is set after focus event completes
            QtCore.QTimer.singleShot(0, lambda: (
                self.prompt.setAlignment(Qt.AlignLeft | Qt.AlignTop),
                self.prompt.moveCursor(QtGui.QTextCursor.Start)
            ))
            QTextEdit.focusInEvent(self.prompt, e)
        
        self.prompt.focusInEvent = focus_in_handler
        
        # Handle mouse clicks to ensure cursor goes to left when clicking empty text box
        def mouse_press_handler(e):
            if self.prompt.toPlainText().strip() == "":
                self.prompt.setAlignment(Qt.AlignLeft | Qt.AlignTop)
                QtCore.QTimer.singleShot(0, lambda: self.prompt.moveCursor(QtGui.QTextCursor.Start))
            QTextEdit.mousePressEvent(self.prompt, e)
        
        self.prompt.mousePressEvent = mouse_press_handler
        
        def focus_out_handler(e):
            self.input_container.setStyleSheet("""
                QWidget {
                    background-color: #2d1b4e;
                    border: 2px solid #4a2c7a;
                    border-radius: 15px;
                }
            """)
            # Center text if empty when losing focus
            if self.prompt.toPlainText().strip() == "":
                self.prompt.setAlignment(Qt.AlignCenter)
            QTextEdit.focusOutEvent(self.prompt, e)
        
        self.prompt.focusOutEvent = focus_out_handler
        
        self.layoutVertical.addStretch()
        self.layoutVertical.addWidget(self.input_container, alignment=Qt.AlignHCenter)
        
        # Set initial size after window is shown
        QtCore.QTimer.singleShot(0, self.update_container_size)
        
        self.send_button.clicked.connect(self.take_user_input)
        
        # PRACTIC ASTEA LE POPULAM NOI CU CE AM GASIT DIN SEARCH
        self.sample_products = [
            {"name": "White Elegant Dress", "price": 89.99, "color": "White", "producer": "LuxeStyle Co.", "sizes": ["XS", "S", "M", "L", "XL"], "image": "white_dress.png"},
            {"name": "Blue Summer Sundress", "price": 59.99, "color": "Blue", "producer": "SunWear Ltd.", "sizes": ["S", "M", "L", "XL"], "image": "blue_dress.png"},
            {"name": "Black Evening Gown", "price": 129.99, "color": "Black", "producer": "Elegance Fashion", "sizes": ["XS", "S", "M", "L"], "image": "black_dress.png"},
            {"name": "Red Casual Dress", "price": 49.99, "color": "Red", "producer": "Urban Wear Inc.", "sizes": ["XS", "S", "M", "L", "XL"], "image": "red_dress.png"},
            {"name": "Green Maxi Dress", "price": 79.99, "color": "Green", "producer": "Nature Threads", "sizes": ["S", "M", "L", "XL"], "image": "green_dress.png"},
            {"name": "Pink Party Dress", "price": 99.99, "color": "Pink", "producer": "Glamour & Co.", "sizes": ["XS", "S", "M", "L"], "image": "pink_dress.png"},
            {"name": "White Casual Shirt", "price": 39.99, "color": "White", "producer": "Basic Essential", "sizes": ["S", "M", "L", "XL"], "image": "white_shirt.png"},
            {"name": "Blue Denim Jacket", "price": 69.99, "color": "Blue", "producer": "Denim Masters", "sizes": ["XS", "S", "M", "L", "XL"], "image": "blue_jacket.png"},
            {"name": "Black Leather Pants", "price": 109.99, "color": "Black", "producer": "Premium Leather", "sizes": ["S", "M", "L"], "image": "black_pants.png"},
            {"name": "Red Sweater", "price": 54.99, "color": "Red", "producer": "Cozy Knits Ltd.", "sizes": ["XS", "S", "M", "L", "XL"], "image": "red_sweater.png"},
            {"name": "Green Silk Blouse", "price": 74.99, "color": "Green", "producer": "Silk Dreams", "sizes": ["S", "M", "L"], "image": "green_blouse.png"},
            {"name": "Pink Hoodie", "price": 44.99, "color": "Pink", "producer": "Comfort Wear", "sizes": ["XS", "S", "M", "L"], "image": "pink_hoodie.png"},
            {"name": "White Sneakers", "price": 94.99, "color": "White", "producer": "SportStep Brands", "sizes": ["5", "6", "7", "8", "9", "10", "11"], "image": "white_sneakers.png"},
            {"name": "Blue Cardigan", "price": 84.99, "color": "Blue", "producer": "Layering Essentials", "sizes": ["S", "M", "L", "XL"], "image": "blue_cardigan.png"},
            {"name": "Black Boots", "price": 119.99, "color": "Black", "producer": "Boot Authority", "sizes": ["5", "6", "7", "8", "9", "10"], "image": "black_boots.png"},
            {"name": "White Summer Shorts", "price": 34.99, "color": "White", "producer": "Casual Vibes", "sizes": ["XS", "S", "M", "L", "XL"], "image": "white_shorts.png"},
            {"name": "Blue Windbreaker", "price": 59.99, "color": "Blue", "producer": "Active Sports", "sizes": ["S", "M", "L", "XL", "XXL"], "image": "blue_windbreaker.png"},
            {"name": "Black Yoga Pants", "price": 79.99, "color": "Black", "producer": "Zen Activewear", "sizes": ["XS", "S", "M", "L", "XL"], "image": "black_yoga.png"},
            {"name": "Red Polo Shirt", "price": 44.99, "color": "Red", "producer": "Classic Polo", "sizes": ["S", "M", "L", "XL", "XXL"], "image": "red_polo.png"},
        ]
        
    def resizeEvent(self, event):
        """Update container size when window is resized"""
        super().resizeEvent(event)
        self.update_container_size()
    
    def update_container_size(self):
        """Update container size based on window size (relative sizing)"""
        window_width = self.width()
        container_width = max(1050, min(1150, int(window_width * 0.35)))
        container_height = 200
        self.input_container.setFixedSize(container_width, container_height)

    # USER INPUT E PROMPTUL CARE SE DA PT CAUTARE
    def take_user_input(self):
        # Get user input from the text field
        user_input = self.prompt.toPlainText().strip()
        
        # Don't search if input is empty
        if not user_input:
            print("\n⚠️  Te rugăm să introduci un termen de căutare.")
            return
        
        # Clear the input field IMMEDIATELY after getting the text (before search)
        self.prompt.clear()
        # Reset alignment to center for placeholder
        self.prompt.setAlignment(Qt.AlignCenter)
        
        # Disable textbox and send button to block input during search
        self.prompt.setEnabled(False)
        self.send_button.setEnabled(False)
        
        # Show progress area and clear previous messages
        self.progress_text.clear()
        self.progress_text.setVisible(True)
        self.results_scroll.setVisible(False)
        
        try:
            # Create callback function to update progress in UI
            def progress_callback(message):
                # Update progress in application UI only (not terminal)
                self.update_progress(message)
            
            print(f"\n🔍 Căutare pentru: '{user_input}'")
            print("=" * 70)
            
            # Call search function from search.py with user input and progress callback
            search_results = search_products(user_input, top_n=10, progress_callback=progress_callback)
            
            # Print results to terminal
            print("\n📊 REZULTATE CĂUTARE:")
            print("=" * 70)
            if search_results:
                print(f"✅ Găsit {len(search_results)} produse:\n")
                for i, result in enumerate(search_results, 1):
                    print(f"{i}. 📦 {result.get('titlu', 'N/A')}")
                    print(f"   🌐 Site: {result.get('site', 'N/A')}")
                    print(f"   🔗 LINK: {result.get('link', 'N/A')}")
                    print(f"   📊 Scor: {result.get('scor_firma_mica', 'N/A')}/100")
                    print(f"   💬 {result.get('descriere', 'N/A')[:100]}...")
                    print(f"   {'─' * 65}\n")
            else:
                print("⚠️  Nu s-au găsit produse pentru căutarea dată.")
            
            print("=" * 70)
            
            # Hide progress area and show results
            self.progress_text.setVisible(False)
            
            # Display search results in UI
            if search_results:
                self.display_search_results(search_results)
            else:
                # Clear display if no results
                self.clear_product_display()
            
        finally:
            # Re-enable textbox and send button after search completes
            self.prompt.setEnabled(True)
            self.send_button.setEnabled(True)
            # Set focus back to textbox for next search
            self.prompt.setFocus()

    def convert_search_result_to_product(self, search_result):
        """Convert search result format to product card format"""
        # Extract color from title or description if possible
        titlu_lower = search_result.get('titlu', '').lower()
        descriere_lower = search_result.get('descriere', '').lower()
        text_total = f"{titlu_lower} {descriere_lower}"
        
        # Try to detect color
        color = "White"  # default
        color_keywords = {
            'white': 'White', 'alb': 'White', 'alba': 'White',
            'blue': 'Blue', 'albastru': 'Blue', 'albastra': 'Blue',
            'black': 'Black', 'negru': 'Black', 'neagra': 'Black',
            'red': 'Red', 'rosu': 'Red', 'rosie': 'Red', 'roșie': 'Red',
            'green': 'Green', 'verde': 'Green', 'verzi': 'Green',
            'pink': 'Pink', 'roz': 'Pink', 'roze': 'Pink'
        }
        
        for keyword, detected_color in color_keywords.items():
            if keyword in text_total:
                color = detected_color
                break
        
        # Extract price if mentioned (look for "lei", "ron", "eur", "$", numbers)
        price = "N/A"
        price_match = re.search(r'(\d+[\.,]?\d*)\s*(lei|ron|eur|\$|€)', text_total, re.IGNORECASE)
        if price_match:
            price = f"{price_match.group(1)} {price_match.group(2).upper()}"
        
        # Use site as producer
        producer = search_result.get('site', 'Unknown')
        
        # Create product dict in the format ProductCard expects
        return {
            'name': search_result.get('titlu', 'No Title'),
            'price': price,
            'color': color,
            'producer': producer,
            'sizes': ['N/A'],  # Sizes not available from search
            'image': None,
            'link': search_result.get('link', ''),
            'descriere': search_result.get('descriere', ''),
            'scor': search_result.get('scor_firma_mica', 0)
        }
    
    def clear_product_display(self):
        """Clear all products from display"""
        while self.results_layout.count():
            child = self.results_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        self.results_scroll.setVisible(False)
    
    def update_progress(self, message):
        """Update progress text area with search messages"""
        self.progress_text.append(message)
        # Auto-scroll to bottom
        self.progress_text.verticalScrollBar().setValue(
            self.progress_text.verticalScrollBar().maximum()
        )
        # Process events to update UI immediately
        QtWidgets.QApplication.processEvents()
    
    def display_search_results(self, search_results):
        """Display search results in the UI"""
        # Clear previous results
        self.clear_product_display()
        
        # Convert and display each search result
        for idx, search_result in enumerate(search_results):
            # Convert search result to product format
            product = self.convert_search_result_to_product(search_result)
            
            # Create and add product card
            card = ProductCard(product)
            row = idx // 3
            col = idx % 3
            self.results_layout.addWidget(card, row, col)
        
        # Show results area
        self.results_scroll.setVisible(True)
    
    def display_products(self, search_query):
        """Display products filtered by search query (legacy - using sample products)"""
        # Clear previous results
        while self.results_layout.count():
            child = self.results_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Filter products based on search query (simple keyword matching)
        filtered_products = [
            p for p in self.sample_products 
            if search_query.lower() in p['name'].lower() or search_query.lower() in p['color'].lower()
        ]
        
        # If no search query, show all products
        if not search_query.strip():
            filtered_products = self.sample_products
        
        for idx, product in enumerate(filtered_products):
            card = ProductCard(product)
            row = idx // 3
            col = idx % 3
            self.results_layout.addWidget(card, row, col)
        
        # Show results area
        self.results_scroll.setVisible(True)

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    
    # Set application-wide dark theme palette for window frames
    app.setStyle('Fusion')  # Use Fusion style for better theme control
    palette = QtGui.QPalette()
    palette.setColor(QtGui.QPalette.Window, QColor(26, 26, 46))  # #1a1a2e
    palette.setColor(QtGui.QPalette.WindowText, QColor(248, 230, 255))  # #F8E6FF
    palette.setColor(QtGui.QPalette.Base, QColor(26, 26, 46))  # #1a1a2e
    palette.setColor(QtGui.QPalette.AlternateBase, QColor(45, 27, 78))  # Dark purple
    palette.setColor(QtGui.QPalette.ToolTipBase, QColor(123, 63, 163))  # #7b3fa3
    palette.setColor(QtGui.QPalette.ToolTipText, QColor(248, 230, 255))  # #F8E6FF
    palette.setColor(QtGui.QPalette.Text, QColor(248, 230, 255))  # #F8E6FF
    palette.setColor(QtGui.QPalette.Button, QColor(45, 27, 78))  # Dark purple
    palette.setColor(QtGui.QPalette.ButtonText, QColor(248, 230, 255))  # #F8E6FF
    palette.setColor(QtGui.QPalette.BrightText, QColor(255, 0, 0))
    palette.setColor(QtGui.QPalette.Link, QColor(123, 63, 163))  # #7b3fa3
    palette.setColor(QtGui.QPalette.Highlight, QColor(123, 63, 163))  # #7b3fa3
    palette.setColor(QtGui.QPalette.HighlightedText, QColor(248, 230, 255))  # #F8E6FF
    app.setPalette(palette)
    
    win = main_window()
    
    win.show()
    sys.exit(app.exec_())
