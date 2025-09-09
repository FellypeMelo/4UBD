-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: localhost
-- Tempo de geração: 09/09/2025 às 16:42
-- Versão do servidor: 10.4.28-MariaDB
-- Versão do PHP: 8.2.4

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Banco de dados: `ubd`
--

-- --------------------------------------------------------

--
-- Estrutura para tabela `Auditoria_Pedido`
--

CREATE TABLE `Auditoria_Pedido` (
  `id_auditoria` int(11) NOT NULL,
  `id_pedido` int(11) DEFAULT NULL,
  `acao` varchar(255) DEFAULT NULL,
  `data_modificacao` timestamp NOT NULL DEFAULT current_timestamp() ON UPDATE current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Despejando dados para a tabela `Auditoria_Pedido`
--

INSERT INTO `Auditoria_Pedido` (`id_auditoria`, `id_pedido`, `acao`, `data_modificacao`) VALUES
(1, 1, 'UPDATE', '2024-09-01 13:30:00'),
(2, 2, 'UPDATE', '2024-09-05 18:00:00'),
(3, 3, 'UPDATE', '2024-09-10 12:45:00'),
(4, 4, 'UPDATE', '2024-09-15 20:15:00'),
(5, 5, 'UPDATE', '2024-08-20 15:00:00'),
(6, 7, 'UPDATE', '2024-09-02 12:00:00'),
(7, 10, 'UPDATE', '2024-09-08 16:00:00'),
(8, 12, 'UPDATE', '2024-08-28 12:35:00');

-- --------------------------------------------------------

--
-- Estrutura para tabela `Cliente`
--

CREATE TABLE `Cliente` (
  `id_cliente` int(11) NOT NULL,
  `nome` varchar(50) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Despejando dados para a tabela `Cliente`
--

INSERT INTO `Cliente` (`id_cliente`, `nome`) VALUES
(1, 'João Silva'),
(2, 'Maria Santos'),
(3, 'Pedro Oliveira'),
(4, 'Ana Costa'),
(5, 'Carlos Pereira'),
(6, 'Juliana Rodrigues'),
(7, 'Marcos Souza'),
(8, 'Fernanda Lima'),
(9, 'Ricardo Almeida'),
(10, 'Patrícia Gomes');

-- --------------------------------------------------------

--
-- Estrutura para tabela `Item_Pedido`
--

CREATE TABLE `Item_Pedido` (
  `id_item` int(11) NOT NULL,
  `id_produto` int(11) DEFAULT NULL,
  `id_pedido` int(11) DEFAULT NULL,
  `quantidade` int(11) DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Despejando dados para a tabela `Item_Pedido`
--

INSERT INTO `Item_Pedido` (`id_item`, `id_produto`, `id_pedido`, `quantidade`) VALUES
(1, 2, 1, 15),
(2, 11, 1, 10),
(3, 12, 1, 20),
(4, 1, 2, 1),
(5, 4, 2, 1),
(6, 5, 2, 1),
(7, 2, 3, 25),
(8, 12, 3, 30),
(9, 3, 4, 2),
(10, 6, 4, 1),
(11, 7, 5, 3),
(12, 9, 5, 2),
(13, 8, 6, 1),
(14, 10, 6, 2),
(15, 2, 7, 40),
(16, 12, 7, 35),
(17, 5, 8, 1),
(18, 6, 8, 1),
(19, 1, 9, 1),
(20, 3, 9, 1),
(21, 4, 10, 2),
(22, 5, 10, 3),
(23, 2, 11, 18),
(24, 11, 11, 15),
(25, 12, 11, 22),
(26, 9, 12, 4),
(27, 10, 12, 3);

-- --------------------------------------------------------

--
-- Estrutura para tabela `Pedido`
--

CREATE TABLE `Pedido` (
  `id_pedido` int(11) NOT NULL,
  `id_cliente` int(11) DEFAULT NULL,
  `data_pedido` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Despejando dados para a tabela `Pedido`
--

INSERT INTO `Pedido` (`id_pedido`, `id_cliente`, `data_pedido`) VALUES
(1, 1, '2024-09-01 13:00:00'),
(2, 2, '2024-09-05 17:30:00'),
(3, 3, '2024-09-10 12:15:00'),
(4, 1, '2024-09-15 19:45:00'),
(5, 4, '2024-08-20 14:20:00'),
(6, 5, '2024-08-25 16:10:00'),
(7, 6, '2024-09-02 11:30:00'),
(8, 7, '2024-08-15 18:40:00'),
(9, 8, '2024-08-10 13:50:00'),
(10, 9, '2024-09-08 15:25:00'),
(11, 10, '2024-09-12 17:15:00'),
(12, 2, '2024-08-28 12:05:00');

-- --------------------------------------------------------

--
-- Estrutura para tabela `Produto`
--

CREATE TABLE `Produto` (
  `id_produto` int(11) NOT NULL,
  `nome` varchar(50) DEFAULT NULL,
  `preco` decimal(9,2) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Despejando dados para a tabela `Produto`
--

INSERT INTO `Produto` (`id_produto`, `nome`, `preco`) VALUES
(1, 'Notebook Dell', 3500.00),
(2, 'Mouse Wireless', 80.00),
(3, 'Teclado Mecânico', 250.00),
(4, 'Monitor 24\"', 900.00),
(5, 'Headset Gamer', 300.00),
(6, 'Webcam HD', 200.00),
(7, 'Impressora Laser', 1200.00),
(8, 'Tablet Samsung', 1500.00),
(9, 'SSD 500GB', 400.00),
(10, 'Memória RAM 16GB', 350.00),
(11, 'Mousepad Grande', 50.00),
(12, 'Cabo HDMI', 30.00);

--
-- Índices para tabelas despejadas
--

--
-- Índices de tabela `Auditoria_Pedido`
--
ALTER TABLE `Auditoria_Pedido`
  ADD PRIMARY KEY (`id_auditoria`),
  ADD KEY `id_pedido` (`id_pedido`);

--
-- Índices de tabela `Cliente`
--
ALTER TABLE `Cliente`
  ADD PRIMARY KEY (`id_cliente`);

--
-- Índices de tabela `Item_Pedido`
--
ALTER TABLE `Item_Pedido`
  ADD PRIMARY KEY (`id_item`),
  ADD KEY `id_produto` (`id_produto`),
  ADD KEY `id_pedido` (`id_pedido`);

--
-- Índices de tabela `Pedido`
--
ALTER TABLE `Pedido`
  ADD PRIMARY KEY (`id_pedido`),
  ADD KEY `id_cliente` (`id_cliente`);

--
-- Índices de tabela `Produto`
--
ALTER TABLE `Produto`
  ADD PRIMARY KEY (`id_produto`);

--
-- AUTO_INCREMENT para tabelas despejadas
--

--
-- AUTO_INCREMENT de tabela `Auditoria_Pedido`
--
ALTER TABLE `Auditoria_Pedido`
  MODIFY `id_auditoria` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=9;

--
-- AUTO_INCREMENT de tabela `Cliente`
--
ALTER TABLE `Cliente`
  MODIFY `id_cliente` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=11;

--
-- AUTO_INCREMENT de tabela `Item_Pedido`
--
ALTER TABLE `Item_Pedido`
  MODIFY `id_item` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=28;

--
-- AUTO_INCREMENT de tabela `Pedido`
--
ALTER TABLE `Pedido`
  MODIFY `id_pedido` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- AUTO_INCREMENT de tabela `Produto`
--
ALTER TABLE `Produto`
  MODIFY `id_produto` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=13;

--
-- Restrições para tabelas despejadas
--

--
-- Restrições para tabelas `Auditoria_Pedido`
--
ALTER TABLE `Auditoria_Pedido`
  ADD CONSTRAINT `Auditoria_Pedido_ibfk_1` FOREIGN KEY (`id_pedido`) REFERENCES `Pedido` (`id_pedido`);

--
-- Restrições para tabelas `Item_Pedido`
--
ALTER TABLE `Item_Pedido`
  ADD CONSTRAINT `Item_Pedido_ibfk_1` FOREIGN KEY (`id_produto`) REFERENCES `Produto` (`id_produto`),
  ADD CONSTRAINT `Item_Pedido_ibfk_2` FOREIGN KEY (`id_pedido`) REFERENCES `Pedido` (`id_pedido`);

--
-- Restrições para tabelas `Pedido`
--
ALTER TABLE `Pedido`
  ADD CONSTRAINT `Pedido_ibfk_1` FOREIGN KEY (`id_cliente`) REFERENCES `Cliente` (`id_cliente`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;