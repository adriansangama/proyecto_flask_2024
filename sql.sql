create procedure usp_procedure(in id_cuenta int,in idBanco varchar(50))

select banco.id,movimientos.idcuenta from tabla where id = 2 and id_banco = "interbanck";


call usp_procedure(2,"Interbank")


"call usp_procedure ({},'{}')".format(id_cuenta,id_banco)