create database pagos;
use pagos;
CREATE TABLE cuenta_login (
    idCuenta INT AUTO_INCREMENT,
    usuario VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE,
    password VARCHAR(100) UNIQUE,
    PRIMARY KEY (idCuenta)
);
CREATE TABLE bancos(
	idBanco int primary key auto_increment,
    banco varchar(50)
);
insert into bancos(banco) values("BBVA Continental"),("BCP"),("Interbank"),("Scotiabank"),("Banco de la Nación");
SELECT * FROM bancos;
CREATE TABLE monedas(
	idMoneda int primary key auto_increment,
    moneda varchar(50)
);
INSERT INTO monedas(moneda) values("SOLES"),("DOLARES"),("EUROS");
SELECT * FROM monedas;

CREATE TABLE tipo_cuenta(
	idTipoCuenta int primary key auto_increment,
    cuenta varchar(50)
);
insert into tipo_cuenta(cuenta) values("Cuenta de Ahorro"),("Cuenta Corriente");
SELECT * FROM tipo_cuenta;

CREATE TABLE categorias(
	idCategoria int primary key auto_increment,
    categoria varchar(50)
);
insert into categorias(categoria) values("Universidad"),("Luz"),("Agua"),("Cable"),("Otros");

CREATE TABLE tiempo(
	idUTiempo int primary key auto_increment,
    tiempo varchar(50)
);
insert into tiempo(tiempo) values("Minutos"),("Horas");

CREATE TABLE cuenta_banco(
	 idCuentaBanco INT PRIMARY KEY AUTO_INCREMENT, 
	 num_cuenta varchar (50) not null,
	 saldo decimal (10,2) not null,
     idBanco int not null,
     idMoneda int not null,
     idTipoCuenta int not null,
     idCuenta int not null,
     foreign key(idBanco) references bancoscuenta_login(idBanco) 
     on delete cascade on update cascade,
     foreign key(idMoneda) references monedas(idMoneda) 
     on delete cascade on update cascade,
     foreign key(idTipoCuenta) references tipo_cuenta(idTipoCuenta) 
     on delete cascade on update cascade,
     foreign key(idCuenta) references cuenta_login(idCuenta) 
     on delete cascade on update cascade
);

CREATE TABLE pagos(
	idPago int primary key auto_increment,
    idCategoria int,
    idCuentaBanco int,
    idCuenta int,
    monto decimal (10,2),
    descripcion text,
    fecha_pago text,
	foreign key(idCategoria) references categorias(idCategoria)
    on delete cascade on update cascade,
    foreign key(idCuentaBanco) references cuenta_banco(idCuentaBanco)
    on delete cascade on update cascade,
    foreign key(idCuenta) references cuenta_login(idCuenta) 
	on delete cascade on update cascade
);

CREATE TABLE proximo_pago(
	idProxPago int primary key auto_increment,
    titulo varchar(50),
    fecha_prox date,
    monto decimal(10,2),
    num_tiempo varchar(50),
    descripcion text,
    idMoneda int,
    idCategoria int,
    idUTiempo int,
    idCuenta int,
    foreign key(idMoneda) references monedas(idMoneda)
    on delete cascade on update cascade,
    foreign key(idCategoria) references categorias(idCategoria)
    on delete cascade on update cascade,
    foreign key(idUTiempo) references tiempo(idUTiempo) 
	on delete cascade on update cascade,
    foreign key(idCuenta) references cuenta_login(idCuenta) 
	on delete cascade on update cascade 
);

/*CREATE PROCEDURE*/
create procedure sp_VerBancos()
select * from bancos;
create procedure sp_VerTiempos()
select * from tiempo;
create procedure sp_VerCategorias()
select * from categorias;
create procedure sp_VerCuentasAbiertas(in id_cuenta int)
select * from cuenta_banco where idCuenta=id_cuenta;

create procedure sp_VerCuentasPorUsuario(in id_cuenta int)
	select cuenta_banco.num_cuenta, cuenta_banco.saldo, bancos.banco,monedas.moneda from cuenta_banco 
    inner join monedas on cuenta_banco.idMoneda=monedas.idMoneda
	inner join bancos on cuenta_banco.idBanco=bancos.idBanco
	where idCuenta=id_cuenta;
    
create procedure sp_VerPagosPorUsuario(in id_cuenta int)
	select pagos.fecha_pago, cuenta_banco.num_cuenta, pagos.descripcion, pagos.monto, categorias.categoria from pagos
    inner join cuenta_banco on pagos.idCuentaBanco=cuenta_banco.idCuentaBanco
    inner join categorias on pagos.idCategoria=categorias.idCategoria
    where cuenta_banco.idCuenta=id_Cuenta order by pagos.fecha_pago DESC;


create procedure sp_VerProxPagos(in id_cuenta int)
	select proximo_pago.titulo, proximo_pago.fecha_prox, proximo_pago.monto, proximo_pago.num_tiempo, tiempo.tiempo from proximo_pago
    inner join tiempo on proximo_pago.idUTiempo=tiempo.idUTiempo
    where proximo_pago.idCuenta=id_Cuenta;

DELIMITER //
CREATE PROCEDURE sp_RealizarPagos(
	IN p_idCategoria INT,
    IN p_idCuentaBanco INT,
    IN p_idCuenta INT,
    IN monto_pago DECIMAL(10, 2),
    IN descripcion TEXT,
    IN fecha_pago TEXT
)
BEGIN
    DECLARE saldo_actual DECIMAL(10, 2);
    -- Obtener el saldo actual de la cuenta bancaria
    SELECT saldo INTO saldo_actual
    FROM cuenta_banco
    WHERE idCuentaBanco = p_idCuentaBanco;

    -- Verificar si el saldo es suficiente para cubrir el pago
    IF saldo_actual >= monto_pago THEN
        -- Actualizar el saldo de la cuenta bancaria
        UPDATE cuenta_banco
        SET saldo = saldo - monto_pago
        WHERE idCuentaBanco = p_idCuentaBanco;

        -- Insertar el registro del pago en la tabla de pagos
        INSERT INTO pagos (idCategoria, idCuentaBanco, idCuenta, monto, descripcion, fecha_pago)
        VALUES (p_idCategoria, p_idCuentaBanco, p_idCuenta, monto_pago, descripcion, fecha_pago);

        -- Retornar un mensaje de éxito
        SELECT 'Pago realizado exitosamente' AS mensaje;
    ELSE
        -- Retornar un mensaje de error si el saldo es insuficiente
        SELECT 'Saldo insuficiente' AS mensaje;
    END IF;
END //
DELIMITER ;


CALL sp_RealizarPagos(1, 1, 1, 100.00, 'Pago de servicios', '07 oct. 2024 - 08:30 am');

		

