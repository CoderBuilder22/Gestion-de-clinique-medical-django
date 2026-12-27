document.addEventListener("DOMContentLoaded", function () {

    const calendarDays = document.getElementById("calendarDays");
    const calendarMonth = document.getElementById("calendarMonth");

    const selectedDateTitle = document.getElementById("selectedDateTitle");
    const selectedAppointments = document.getElementById("selectedAppointments");

    const prevMonth = document.getElementById("prevMonth");
    const nextMonth = document.getElementById("nextMonth");

    const appointmentElements = document.querySelectorAll(".appointment-data");

    const appointments = Array.from(appointmentElements).map(element => ({
        id: element.dataset.id,
        date: element.dataset.date,
        time: element.dataset.time,
        patient: element.dataset.patient,
        status: element.dataset.status,
        reason: element.dataset.reason
    }));

    const appointmentsByDate = {};

    appointments.forEach(appointment => {

        if (!appointmentsByDate[appointment.date]) {
            appointmentsByDate[appointment.date] = [];
        }

        appointmentsByDate[appointment.date].push(appointment);

    });


    let currentDate = new Date();
    let selectedDate = new Date();


    const statusClasses = {
        Pending: "pending",
        Confirmed: "confirmed",
        Cancelled: "cancelled",
        Completed: "completed"
    };


    function formatDate(date) {

        return date.getFullYear() + "-" +
            String(date.getMonth() + 1).padStart(2, "0") + "-" +
            String(date.getDate()).padStart(2, "0");

    }


    function renderCalendar() {

        calendarDays.innerHTML = "";

        const year = currentDate.getFullYear();
        const month = currentDate.getMonth();

        calendarMonth.textContent = currentDate.toLocaleDateString(
            "en-US",
            {
                month: "long",
                year: "numeric"
            }
        );


        const firstDay = new Date(year, month, 1);
        const lastDay = new Date(year, month + 1, 0);

        const startingDay = (firstDay.getDay() + 6) % 7;

        const totalDays = lastDay.getDate();


        // Empty cells before the first day

        for (let i = 0; i < startingDay; i++) {

            const emptyCell = document.createElement("div");

            emptyCell.className = "calendar-day empty-day";

            calendarDays.appendChild(emptyCell);

        }


        // Calendar dates

        for (let day = 1; day <= totalDays; day++) {

            const date = new Date(year, month, day);

            const dateString = formatDate(date);

            const dayAppointments = appointmentsByDate[dateString] || [];

            const dayButton = document.createElement("button");

            dayButton.type = "button";
            dayButton.className = "calendar-day";


            const number = document.createElement("span");

            number.className = "day-number";
            number.textContent = day;

            dayButton.appendChild(number);


            // Today's date

            if (dateString === formatDate(new Date())) {
                dayButton.classList.add("today");
            }


            // Selected date

            if (dateString === formatDate(selectedDate)) {
                dayButton.classList.add("selected-day");
            }


            // Appointment indicators

            if (dayAppointments.length > 0) {

                dayButton.classList.add("has-appointments");

                const indicators = document.createElement("div");

                indicators.className = "day-indicators";

                const uniqueStatuses = [
                    ...new Set(dayAppointments.map(a => a.status))
                ];

                uniqueStatuses.forEach(status => {

                    const dot = document.createElement("span");

                    dot.className =
                        "legend-dot " +
                        (statusClasses[status] || "pending") + "-dot";

                    indicators.appendChild(dot);

                });

                dayButton.appendChild(indicators);


                const count = document.createElement("small");

                count.className = "day-count";
                count.textContent = dayAppointments.length;

                dayButton.appendChild(count);

            }


            dayButton.addEventListener("click", function () {

                selectedDate = date;

                renderCalendar();

                showAppointments(dateString);

            });


            calendarDays.appendChild(dayButton);

        }

    }


    function showAppointments(dateString) {

        const date = new Date(dateString + "T00:00:00");

        selectedDateTitle.textContent = date.toLocaleDateString(
            "en-US",
            {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric"
            }
        );


        selectedAppointments.innerHTML = "";

        const dayAppointments = appointmentsByDate[dateString] || [];


        if (dayAppointments.length === 0) {

            const emptyMessage = document.createElement("p");

            emptyMessage.className = "schedule-empty";
            emptyMessage.textContent = "No appointments scheduled for this date.";

            selectedAppointments.appendChild(emptyMessage);

            return;

        }


        dayAppointments.forEach(appointment => {

            const card = document.createElement("div");

            card.className = "schedule-appointment";


            const top = document.createElement("div");

            top.className = "schedule-appointment-top";


            const patient = document.createElement("strong");

            patient.textContent = appointment.patient;


            const status = document.createElement("span");

            const statusClass = statusClasses[appointment.status] || "pending";

            status.className = "appointment-badge status-" + statusClass;

            status.textContent = appointment.status;


            top.appendChild(patient);
            top.appendChild(status);


            const time = document.createElement("p");

            time.className = "schedule-time";

            time.innerHTML = '<i class="bi bi-clock"></i> ';

            const timeText = document.createTextNode(appointment.time);

            time.appendChild(timeText);


            const reason = document.createElement("p");

            reason.className = "schedule-reason";

            reason.textContent = appointment.reason;


            card.appendChild(top);
            card.appendChild(time);
            card.appendChild(reason);


            selectedAppointments.appendChild(card);

        });

    }


    // Previous month

    prevMonth.addEventListener("click", function () {

        currentDate.setMonth(currentDate.getMonth() - 1);

        selectedDate = new Date(
            currentDate.getFullYear(),
            currentDate.getMonth(),
            1
        );

        renderCalendar();

        showAppointments(formatDate(selectedDate));

    });


    // Next month

    nextMonth.addEventListener("click", function () {

        currentDate.setMonth(currentDate.getMonth() + 1);

        selectedDate = new Date(
            currentDate.getFullYear(),
            currentDate.getMonth(),
            1
        );

        renderCalendar();

        showAppointments(formatDate(selectedDate));

    });


    // Initial calendar

    renderCalendar();

    showAppointments(formatDate(selectedDate));

});