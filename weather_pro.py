import tkinter as tk
from tkinter import ttk, messagebox
import requests

API_KEY = "afd0b76d5612b6359de6ccd13d4078bc"  # your key

class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Dashboard")
        self.root.geometry("420x600")
        self.root.configure(bg="#F5F9FF")

        self.unit = "C"           # current display unit
        self.last_temp_c = None   # latest temp in Celsius
        self.last_wind_ms = None  # latest wind in m/s

        # ---------- UI ----------
        title = tk.Label(root, text="Weather Dashboard",
                         font=("Arial", 18, "bold"), bg="#F5F9FF")
        title.pack(pady=20)

        search_frame = tk.Frame(root, bg="#F5F9FF")
        search_frame.pack(pady=10)

        tk.Label(search_frame, text="Enter City:", font=("Arial", 12),
                 bg="#F5F9FF").pack(side="left", padx=(10, 5))

        self.city_var = tk.StringVar(value="Delhi")
        tk.Entry(search_frame, textvariable=self.city_var,
                 font=("Arial", 12), width=14, justify="center").pack(side="left", padx=5)

        tk.Button(search_frame, text="Search", command=self.fetch_weather,
                  bg="#2196F3", fg="white", font=("Arial", 11, "bold"),
                  relief="flat", padx=12, pady=5).pack(side="left", padx=(5, 10))

        unit_frame = tk.Frame(root, bg="#F5F9FF")
        unit_frame.pack(pady=10)
        tk.Label(unit_frame, text="Temperature Unit:", font=("Arial", 11),
                 bg="#F5F9FF").pack(side="left", padx=(10, 5))
        self.c_btn = tk.Button(unit_frame, text="°C",
                               command=lambda: self.set_unit("C"),
                               bg="#4CAF50", fg="white", font=("Arial", 11, "bold"),
                               relief="flat", padx=10, pady=4)
        self.c_btn.pack(side="left", padx=3)
        self.f_btn = tk.Button(unit_frame, text="°F",
                               command=lambda: self.set_unit("F"),
                               bg="#BDBDBD", fg="white", font=("Arial", 11, "bold"),
                               relief="flat", padx=10, pady=4)
        self.f_btn.pack(side="left", padx=(3, 10))

        card = tk.Frame(root, bg="#E3F2FD", relief="raised", bd=1)
        card.pack(pady=20, padx=10, fill="both", expand=True)

        self.icon_label = tk.Label(card, text="🌤️", font=("Arial", 60), bg="#E3F2FD")
        self.icon_label.pack(pady=10)

        self.city_label = tk.Label(card, text="City, Country",
                                   font=("Arial", 18, "bold"), bg="#E3F2FD", fg="#1976D2")
        self.city_label.pack(pady=(0, 5))

        self.temp_label = tk.Label(card, text="--°C",
                                   font=("Arial", 40, "bold"), bg="#E3F2FD", fg="#2196F3")
        self.temp_label.pack(pady=(0, 10))

        self.desc_label = tk.Label(card, text="--",
                                   font=("Arial", 16, "bold"), bg="#E3F2FD", fg="#424242")
        self.desc_label.pack(pady=(0, 10))

        row1 = tk.Frame(card, bg="#E3F2FD"); row1.pack(pady=5)
        tk.Label(row1, text="🌬️ Wind:", font=("Arial", 13),
                 bg="#E3F2FD").pack(side="left", padx=(20, 5))
        self.wind_label = tk.Label(row1, text="--", font=("Arial", 13, "bold"),
                                   bg="#E3F2FD", fg="#2196F3"); self.wind_label.pack(side="left")

        row2 = tk.Frame(card, bg="#E3F2FD"); row2.pack(pady=5)
        tk.Label(row2, text="💧 Humidity:", font=("Arial", 13),
                 bg="#E3F2FD").pack(side="left", padx=(20, 5))
        self.humidity_label = tk.Label(row2, text="--", font=("Arial", 13, "bold"),
                                       bg="#E3F2FD", fg="#2196F3"); self.humidity_label.pack(side="left")

        row3 = tk.Frame(card, bg="#E3F2FD"); row3.pack(pady=5)
        tk.Label(row3, text="📊 Pressure:", font=("Arial", 13),
                 bg="#E3F2FD").pack(side="left", padx=(20, 5))
        self.pressure_label = tk.Label(row3, text="--", font=("Arial", 13, "bold"),
                                       bg="#E3F2FD", fg="#2196F3"); self.pressure_label.pack(side="left")

    # ---------- logic ----------
    def set_unit(self, unit):
        self.unit = unit
        if unit == "C":
            self.c_btn.config(bg="#4CAF50"); self.f_btn.config(bg="#BDBDBD")
        else:
            self.c_btn.config(bg="#BDBDBD"); self.f_btn.config(bg="#FF9800")
        self.update_display_from_cache()

    def fetch_weather(self):
        city = self.city_var.get().strip()
        if not city:
            messagebox.showerror("Error", "Please enter a city name")
            return

        # Always ask API in metric (Celsius + m/s)
        url = (
            f"http://api.openweathermap.org/data/2.5/weather"
            f"?q={city}&appid={API_KEY}&units=metric"
        )
        try:
            resp = requests.get(url, timeout=8)
            data = resp.json()
            if data.get("cod") != 200:
                raise Exception(data.get("message", "API error"))

            self.city_label.config(
                text=f"{data['name']}, {data.get('sys', {}).get('country', 'N/A')}"
            )

            desc = data["weather"][0]["description"].title()
            icon_code = data["weather"][0]["icon"]
            self.desc_label.config(text=desc)

            icon_map = {
                "01d": "☀️", "01n": "🌙", "02d": "⛅", "02n": "🌙⛅",
                "03d": "☁️", "03n": "☁️", "04d": "☁️", "04n": "☁️",
                "09d": "🌦️", "09n": "🌦️", "10d": "🌧️", "10n": "🌧️",
                "11d": "⛈️", "11n": "⛈️", "13d": "❄️", "13n": "❄️",
                "50d": "🌫️", "50n": "🌫️",
            }
            self.icon_label.config(text=icon_map.get(icon_code, "🌤️"))

            # cache base metric values
            self.last_temp_c = float(data["main"]["temp"])
            self.last_wind_ms = float(data["wind"]["speed"])
            self.humidity_label.config(text=f"{data['main']['humidity']}%")
            self.pressure_label.config(text=f"{data['main']['pressure']} hPa")

            self.update_display_from_cache()

        except Exception as e:
            messagebox.showerror(
                "Weather Error",
                f"City '{city}' not found or network issue.\n{e}",
            )

    def update_display_from_cache(self):
        if self.last_temp_c is None:
            return  # nothing fetched yet
        if self.unit == "C":
            temp = self.last_temp_c
            wind = self.last_wind_ms * 3.6   # m/s → km/h
            self.temp_label.config(text=f"{temp:.1f}°C")
            self.wind_label.config(text=f"{wind:.1f} km/h")
        else:
            temp_f = self.last_temp_c * 9/5 + 32
            wind_mph = self.last_wind_ms * 2.237
            self.temp_label.config(text=f"{temp_f:.1f}°F")
            self.wind_label.config(text=f"{wind_mph:.1f} mph")

if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherApp(root)
    root.mainloop()
