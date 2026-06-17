-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Хост: 127.0.0.1
-- Час створення: Чрв 17 2026 р., 20:50
-- Версія сервера: 10.4.32-MariaDB
-- Версія PHP: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- База даних: `hotel`
--

-- --------------------------------------------------------

--
-- Структура таблиці `guests`
--

CREATE TABLE `guests` (
  `Guest_ID` int(11) NOT NULL,
  `First_Name` varchar(50) NOT NULL,
  `Last_Name` varchar(50) NOT NULL,
  `Phone` varchar(20) DEFAULT NULL,
  `Email` varchar(100) DEFAULT NULL,
  `Document_ID` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Дамп даних таблиці `guests`
--

INSERT INTO `guests` (`Guest_ID`, `First_Name`, `Last_Name`, `Phone`, `Email`, `Document_ID`) VALUES
(1, 'Олександр', 'Коваленко', '+380501234567', 'o.kovalenko@email.com', 'AB123456'),
(2, 'Марія', 'Петренко', '+380671234567', 'maria.p@email.com', 'CD987654'),
(3, 'Дмитро', 'Сидоренко', '+380639876543', 'dmytro_syd@email.com', 'EF456789'),
(4, 'Олена', 'Ткачук', '+380991112233', 'olena.tkachuk@email.com', 'GH321654');

-- --------------------------------------------------------

--
-- Структура таблиці `payments`
--

CREATE TABLE `payments` (
  `Payment_ID` int(11) NOT NULL,
  `Reservation_ID` int(11) NOT NULL,
  `Amount` decimal(10,2) NOT NULL,
  `Payment_Date` datetime NOT NULL DEFAULT current_timestamp(),
  `Method` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Дамп даних таблиці `payments`
--

INSERT INTO `payments` (`Payment_ID`, `Reservation_ID`, `Amount`, `Payment_Date`, `Method`) VALUES
(2, 2, 7000.00, '2026-06-11 11:11:45', 'Картка'),
(3, 3, 4800.00, '2026-06-12 11:41:52', 'Картка');

-- --------------------------------------------------------

--
-- Структура таблиці `reservations`
--

CREATE TABLE `reservations` (
  `Reservation_ID` int(11) NOT NULL,
  `Guest_ID` int(11) NOT NULL,
  `Room_ID` int(11) NOT NULL,
  `Check_In_Date` date NOT NULL,
  `Check_Out_Date` date NOT NULL,
  `Total_Price` decimal(10,2) NOT NULL,
  `Status` varchar(20) NOT NULL DEFAULT 'Заплановано'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Дамп даних таблиці `reservations`
--

INSERT INTO `reservations` (`Reservation_ID`, `Guest_ID`, `Room_ID`, `Check_In_Date`, `Check_Out_Date`, `Total_Price`, `Status`) VALUES
(2, 1, 7, '2026-06-11', '2026-06-13', 7000.00, 'Активне'),
(3, 3, 1, '2026-06-11', '2026-06-15', 4800.00, 'Активне');

-- --------------------------------------------------------

--
-- Структура таблиці `rooms`
--

CREATE TABLE `rooms` (
  `Room_ID` int(11) NOT NULL,
  `Room_Number` varchar(10) NOT NULL,
  `Type_ID` int(11) NOT NULL,
  `Floor` int(11) NOT NULL,
  `Status` varchar(20) NOT NULL DEFAULT 'Вільний'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Дамп даних таблиці `rooms`
--

INSERT INTO `rooms` (`Room_ID`, `Room_Number`, `Type_ID`, `Floor`, `Status`) VALUES
(1, '101', 2, 1, 'Зайнятий'),
(2, '102', 2, 1, 'Вільний'),
(3, '103', 1, 1, 'Вільний'),
(4, '104', 4, 1, 'Вільний'),
(5, '201', 3, 2, 'Вільний'),
(6, '202', 1, 2, 'Вільний'),
(7, '203', 5, 2, 'Зайнятий'),
(8, '204', 4, 2, 'Вільний'),
(9, '301', 1, 3, 'Вільний'),
(10, '302', 2, 3, 'Вільний'),
(11, '303', 2, 3, 'Вільний'),
(12, '304', 5, 3, 'Вільний');

-- --------------------------------------------------------

--
-- Структура таблиці `room_types`
--

CREATE TABLE `room_types` (
  `Type_ID` int(11) NOT NULL,
  `Name` varchar(50) NOT NULL,
  `Base_Price` decimal(10,2) NOT NULL,
  `Capacity` int(11) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Дамп даних таблиці `room_types`
--

INSERT INTO `room_types` (`Type_ID`, `Name`, `Base_Price`, `Capacity`) VALUES
(1, 'Економ', 800.00, 1),
(2, 'Стандарт', 1200.00, 2),
(3, 'Напівлюкс', 2000.00, 2),
(4, 'Сімейний', 2500.00, 4),
(5, 'Люкс', 3500.00, 2);

--
-- Індекси збережених таблиць
--

--
-- Індекси таблиці `guests`
--
ALTER TABLE `guests`
  ADD PRIMARY KEY (`Guest_ID`),
  ADD KEY `Last_Name` (`Last_Name`);

--
-- Індекси таблиці `payments`
--
ALTER TABLE `payments`
  ADD PRIMARY KEY (`Payment_ID`),
  ADD KEY `FK_Payments_Reservations` (`Reservation_ID`);

--
-- Індекси таблиці `reservations`
--
ALTER TABLE `reservations`
  ADD PRIMARY KEY (`Reservation_ID`),
  ADD KEY `FK_Reservations_Guests` (`Guest_ID`),
  ADD KEY `FK_Reservations_Rooms` (`Room_ID`);

--
-- Індекси таблиці `rooms`
--
ALTER TABLE `rooms`
  ADD PRIMARY KEY (`Room_ID`),
  ADD UNIQUE KEY `Room_Number` (`Room_Number`),
  ADD KEY `FK_Rooms_RoomTypes` (`Type_ID`);

--
-- Індекси таблиці `room_types`
--
ALTER TABLE `room_types`
  ADD PRIMARY KEY (`Type_ID`);

--
-- AUTO_INCREMENT для збережених таблиць
--

--
-- AUTO_INCREMENT для таблиці `guests`
--
ALTER TABLE `guests`
  MODIFY `Guest_ID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=5;

--
-- AUTO_INCREMENT для таблиці `payments`
--
ALTER TABLE `payments`
  MODIFY `Payment_ID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT для таблиці `reservations`
--
ALTER TABLE `reservations`
  MODIFY `Reservation_ID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT для таблиці `rooms`
--
ALTER TABLE `rooms`
  MODIFY `Room_ID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT для таблиці `room_types`
--
ALTER TABLE `room_types`
  MODIFY `Type_ID` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=6;

--
-- Обмеження зовнішнього ключа збережених таблиць
--

--
-- Обмеження зовнішнього ключа таблиці `payments`
--
ALTER TABLE `payments`
  ADD CONSTRAINT `FK_Payments_Reservations` FOREIGN KEY (`Reservation_ID`) REFERENCES `reservations` (`Reservation_ID`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Обмеження зовнішнього ключа таблиці `reservations`
--
ALTER TABLE `reservations`
  ADD CONSTRAINT `FK_Reservations_Guests` FOREIGN KEY (`Guest_ID`) REFERENCES `guests` (`Guest_ID`) ON UPDATE CASCADE,
  ADD CONSTRAINT `FK_Reservations_Rooms` FOREIGN KEY (`Room_ID`) REFERENCES `rooms` (`Room_ID`) ON UPDATE CASCADE;

--
-- Обмеження зовнішнього ключа таблиці `rooms`
--
ALTER TABLE `rooms`
  ADD CONSTRAINT `FK_Rooms_RoomTypes` FOREIGN KEY (`Type_ID`) REFERENCES `room_types` (`Type_ID`) ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
