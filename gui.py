import customtkinter as ctk
import threading
import asyncio
from main import run_scraper 

ctk.set_appearance_mode("dark")  #dark mode
ctk.set_default_color_theme("blue")  #button color

class ScraperApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Rightmove Scraper Pro")
        self.geometry("450x400")
        self.resizable(False, False)

        self.cities = {
            "London (All)": "REGION^87490",
            "Mayfair, Central London": "REGION%5E87523",
            "Camden (London Borough)": "REGION%5E93941",
            "Greenwich (London Borough)": "REGION%5E61226"
        }

        self.create_widgets()

    def create_widgets(self):
        #title
        self.label_title = ctk.CTkLabel(self, text="Rightmove Scraper Pro", font=ctk.CTkFont(size=20, weight="bold"))
        self.label_title.pack(pady=(20, 10))

                #Choose city
        self.label_city = ctk.CTkLabel(self, text="Choose city:")
        self.label_city.pack(anchor="w", padx=40)
        
        self.city_var = ctk.StringVar(value="London (All)")
        self.combo_city = ctk.CTkOptionMenu(self, variable=self.city_var, values=list(self.cities.keys()))
        self.combo_city.pack(fill="x", padx=40, pady=(0, 15))

        self.label_pages = ctk.CTkLabel(self, text="Number of pages (depth): 3")
        self.label_pages.pack(anchor="w", padx=40)
        
        self.slider_pages = ctk.CTkSlider(self, from_=1, to=42, number_of_steps=41, command=self.update_pages_label)
        self.slider_pages.set(3)
        self.slider_pages.pack(fill="x", padx=40, pady=(0, 15))

        self.label_tabs = ctk.CTkLabel(self, text="Parallel tabs (speed): 3")       #Slider: Number of parallel tabs (speed)
        self.label_tabs.pack(anchor="w", padx=40)
        
        self.slider_tabs = ctk.CTkSlider(self, from_=1, to=15, number_of_steps=14, command=self.update_tabs_label)
        self.slider_tabs.set(3)
        self.slider_tabs.pack(fill="x", padx=40, pady=(0, 25))

        # button to start scraping
        self.btn_start = ctk.CTkButton(self, text="🚀 Start Scraping", height=40, command=self.start_scraping)
        self.btn_start.pack(fill="x", padx=40)
        
        # status label
        self.label_status = ctk.CTkLabel(self, text="", text_color="gray")
        self.label_status.pack(pady=10)

    #Functions to update labels when sliders are moved
    def update_pages_label(self, value):
        self.label_pages.configure(text=f"Number of pages (depth): {int(value)}")

    def update_tabs_label(self, value):
        self.label_tabs.configure(text=f"Parallel tabs (speed): {int(value)}")

    def start_scraping(self):
        self.btn_start.configure(state="disabled", text="⏳ Scraping in progress...")
        self.label_status.configure(text="Watch the progress in the console (terminal)")

        # Collect data from the interface
        city_name = self.city_var.get()
        location_id = self.cities[city_name]
        pages = int(self.slider_pages.get())
        tabs = int(self.slider_tabs.get())

#Start the scraper in a separate thread (to prevent the window from freezing)
        threading.Thread(target=self.run_async_scraper, args=(location_id, pages, tabs), daemon=True).start()

    def run_async_scraper(self, location_id, pages, tabs):
#Run the asynchronous function
        asyncio.run(run_scraper(location_id, pages, tabs))
        
#Return the button to its original state after completion
        self.btn_start.configure(state="normal", text="🚀 Start Scraping")
        self.label_status.configure(text="✅ Successfully completed! Files in the data folder.", text_color="green")

if __name__ == "__main__":
    app = ScraperApp()
    app.mainloop()