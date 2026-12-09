# Soal 3: Sistem Parkir Gedung
# Python 3.8+ | Tanpa library eksternal

slots = []
for number in range(1, 7):
    slots.append(["M" + str(number).zfill(2), "Motor", ""])
for number in range(1, 5):
    slots.append(["C" + str(number).zfill(2), "Mobil", ""])

members = [
    ["BP 1234 AA", "Motor"],
    ["BP 5678 BB", "Mobil"]
]
parked = []
history = []
ticket_counter = 1


def get_number(prompt, minimum, maximum):
    """Validasi input angka dan rentang."""
    while True:
        value = input(prompt).strip()
        try:
            number = int(value)
        except ValueError:
            print("Input harus berupa angka.")
            continue
        if number < minimum or number > maximum:
            print("Pilihan di luar batas.")
            continue
        return number


def show_menu():
    print("\n========== SISTEM PARKIR GEDUNG ==========")
    print("1. Kendaraan masuk")
    print("2. Kendaraan keluar")
    print("3. Denah slot")
    print("4. Cari kendaraan")
    print("5. Rekap")
    print("0. Tutup")


def convert_time(time_text):
    """Ubah HH:MM menjadi menit sejak pukul 00:00. Return None jika salah."""
    parts = time_text.strip().split(":")
    if len(parts) != 2:
        return None
    if len(parts[0]) != 2 or len(parts[1]) != 2:
        return None
    if not parts[0].isdigit() or not parts[1].isdigit():
        return None
    hour = int(parts[0])
    minute = int(parts[1])
    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        return None
    return hour * 60 + minute


def get_valid_time(prompt):
    while True:
        time_text = input(prompt).strip()
        minutes = convert_time(time_text)
        if minutes is not None:
            return time_text, minutes
        print("Format jam salah. Gunakan HH:MM, contoh 08:05.")


def find_parked(plate):
    for vehicle in parked:
        if vehicle[1] == plate:
            return vehicle
    return None


def find_member(plate):
    for member in members:
        if member[0] == plate:
            return True
    return False


def find_empty_slot(vehicle_type):
    for slot in slots:
        if slot[1] == vehicle_type and slot[2] == "":
            return slot
    return None


def print_ticket(ticket_no, plate, slot_code, entry_time):
    print("\n========== KARCIS PARKIR ==========")
    print("Nomor tiket :", ticket_no)
    print("Plat        :", plate)
    print("Slot        :", slot_code)
    print("Jam masuk   :", entry_time)


def vehicle_entry():
    global ticket_counter
    plate = input("\nMasukkan plat kendaraan: ").strip().upper()
    while plate == "":
        print("Plat tidak boleh kosong.")
        plate = input("Masukkan plat kendaraan: ").strip().upper()

    if find_parked(plate) is not None:
        print("Kendaraan dengan plat tersebut masih berada di dalam.")
        return

    print("Jenis kendaraan: 1 Motor, 2 Mobil")
    type_choice = get_number("Pilih jenis: ", 1, 2)
    vehicle_type = "Motor" if type_choice == 1 else "Mobil"

    entry_time, entry_minutes = get_valid_time("Jam masuk (HH:MM): ")
    slot = find_empty_slot(vehicle_type)
    if slot is None:
        print("PARKIR PENUH. Tidak ada slot kosong untuk", vehicle_type + ".")
        return

    slot[2] = plate
    ticket = "T" + str(ticket_counter).zfill(4)
    parked.append([ticket, plate, vehicle_type, slot[0], entry_minutes])
    print_ticket(ticket, plate, slot[0], entry_time)
    ticket_counter += 1


def calculate_duration(entry_minutes, exit_minutes):
    return exit_minutes - entry_minutes


def calculate_fee(vehicle_type, duration_minutes, lost_ticket, plate):
    if duration_minutes <= 15 or find_member(plate):
        fee = 0
    else:
        rounded_hours = (duration_minutes + 59) // 60
        if vehicle_type == "Motor":
            fee = 2000 + max(0, rounded_hours - 1) * 1000
            fee = min(fee, 10000)
        else:
            fee = 5000 + max(0, rounded_hours - 1) * 3000
            fee = min(fee, 25000)

    if lost_ticket:
        fee += 25000
    return fee


def format_duration(duration_minutes):
    hours = duration_minutes // 60
    minutes = duration_minutes % 60
    return str(hours) + " jam " + str(minutes) + " menit"


def print_receipt(vehicle, exit_time, duration, fee, lost_ticket):
    print("\n========== STRUK PARKIR ==========")
    print("Nomor tiket :", vehicle[0])
    print("Plat        :", vehicle[1])
    print("Jenis       :", vehicle[2])
    print("Slot        :", vehicle[3])
    print("Jam keluar  :", exit_time)
    print("Durasi      :", format_duration(duration))
    if lost_ticket:
        print("Denda karcis hilang: Rp25.000")
    print("TOTAL       : Rp" + format(fee, ",").replace(",", "."))


def vehicle_exit():
    plate = input("\nMasukkan plat kendaraan: ").strip().upper()
    vehicle = find_parked(plate)
    if vehicle is None:
        print("Kendaraan tidak ditemukan.")
        return

    exit_time, exit_minutes = get_valid_time("Jam keluar (HH:MM): ")
    if exit_minutes < vehicle[4]:
        print("Jam keluar tidak boleh lebih awal dari jam masuk.")
        return

    while True:
        lost = input("Karcis hilang? (y/n): ").strip().lower()
        if lost == "y" or lost == "n":
            break
        print("Masukkan y atau n.")

    duration = calculate_duration(vehicle[4], exit_minutes)
    fee = calculate_fee(vehicle[2], duration, lost == "y", plate)
    print_receipt(vehicle, exit_time, duration, fee, lost == "y")

    history.append([vehicle[0], vehicle[1], vehicle[2], duration, fee])
    for slot in slots:
        if slot[0] == vehicle[3]:
            slot[2] = ""
            break
    parked.remove(vehicle)


def show_layout():
    print("\n========== DENAH SLOT ==========")
    for index, slot in enumerate(slots):
        plate = slot[2] if slot[2] != "" else "----"
        print("[{}: {}]".format(slot[0], plate), end="  ")
        if (index + 1) % 3 == 0:
            print()
    if len(slots) % 3 != 0:
        print()

    empty_motor = 0
    empty_car = 0
    for slot in slots:
        if slot[2] == "":
            if slot[1] == "Motor":
                empty_motor += 1
            else:
                empty_car += 1
    print("Slot kosong: motor", empty_motor, ", mobil", empty_car)


def search_vehicle():
    plate = input("\nMasukkan plat kendaraan: ").strip().upper()
    vehicle = find_parked(plate)
    if vehicle is None:
        print("Kendaraan tidak ditemukan atau sudah keluar.")
        return
    hour = vehicle[4] // 60
    minute = vehicle[4] % 60
    print("Plat:", vehicle[1])
    print("Jenis:", vehicle[2])
    print("Slot:", vehicle[3])
    print("Jam masuk: {:02d}:{:02d}".format(hour, minute))


def show_summary():
    print("\n========== REKAP PARKIR ==========")
    total_entered = len(history) + len(parked)
    total_exited = len(history)
    print("Masuk:", total_entered, "| Keluar:", total_exited,
          "| Di dalam:", len(parked))

    motor_income = 0
    car_income = 0
    free_count = 0
    longest_duration = -1
    longest_plate = ""

    for record in history:
        if record[2] == "Motor":
            motor_income += record[4]
        else:
            car_income += record[4]
        if record[4] == 0:
            free_count += 1
        if record[3] > longest_duration:
            longest_duration = record[3]
            longest_plate = record[1]

    print("Pendapatan motor: Rp" + format(motor_income, ",").replace(",", "."))
    print("Pendapatan mobil: Rp" + format(car_income, ",").replace(",", "."))
    print("Total pendapatan: Rp" +
          format(motor_income + car_income, ",").replace(",", "."))
    print("Parkir gratis:", free_count, "kendaraan")

    if longest_duration == -1:
        print("Durasi terlama: Belum ada data kendaraan keluar.")
    else:
        print("Durasi terlama:", longest_plate, "(",
              format_duration(longest_duration) + ")")


def main():
    while True:
        show_menu()
        choice = get_number("Pilih menu: ", 0, 5)
        if choice == 1:
            vehicle_entry()
        elif choice == 2:
            vehicle_exit()
        elif choice == 3:
            show_layout()
        elif choice == 4:
            search_vehicle()
        elif choice == 5:
            show_summary()
        elif choice == 0:
            print("Program parkir ditutup. Terima kasih.")
            break


if __name__ == "__main__":
    main()