// =========================================================================
// JEI JEI AUTOS - Sistema de Gestión
// Controlador de Validación en Tiempo Real, Roles, Fortaleza y Dashboard
// =========================================================================

document.addEventListener('DOMContentLoaded', () => {

    // -------------------------------------------------------------
    // 1. ANIMACIÓN DESLIZANTE PANEL LOGIN / REGISTRO
    // -------------------------------------------------------------
    const signUpButton = document.getElementById('signUp');
    const signInButton = document.getElementById('signIn');
    const container = document.getElementById('container');

    if (signUpButton && signInButton && container) {
        signUpButton.addEventListener('click', () => {
            container.classList.add("right-panel-active");
        });
        signInButton.addEventListener('click', () => {
            container.classList.remove("right-panel-active");
        });
    }

    const mobSignIn = document.getElementById('mobSignIn');
    const mobSignUp = document.getElementById('mobSignUp');
    if (mobSignIn && mobSignUp && container) {
        mobSignIn.addEventListener('click', () => {
            container.classList.remove("right-panel-active");
            mobSignIn.classList.add('active');
            mobSignUp.classList.remove('active');
        });
        mobSignUp.addEventListener('click', () => {
            container.classList.add("right-panel-active");
            mobSignUp.classList.add('active');
            mobSignIn.classList.remove('active');
        });
    }

    // -------------------------------------------------------------
    // 2. MOSTRAR / OCULTAR CONTRASEÑA (TOGGLE EYE)
    // -------------------------------------------------------------
    function setupPasswordToggle(buttonId, inputId, iconId) {
        const btn = document.getElementById(buttonId);
        const input = document.getElementById(inputId);
        const icon = document.getElementById(iconId);

        if (btn && input && icon) {
            btn.addEventListener('click', (e) => {
                e.preventDefault();
                if (input.type === 'password') {
                    input.type = 'text';
                    icon.classList.remove('fa-eye');
                    icon.classList.add('fa-eye-slash');
                } else {
                    input.type = 'password';
                    icon.classList.remove('fa-eye-slash');
                    icon.classList.add('fa-eye');
                }
            });
        }
    }

    setupPasswordToggle('toggleRegEye', 'regPassword', 'iconEyeReg');
    setupPasswordToggle('toggleRegEyeConfirm', 'regPasswordConfirm', 'iconEyeRegConfirm');
    setupPasswordToggle('toggleLogEye', 'logPass', 'iconEyeLog');

    // -------------------------------------------------------------
    // 3. DESCRIPCIÓN DINÁMICA DE LOS 3 ROLES EN EL REGISTRO
    // -------------------------------------------------------------
    const regRolSelect = document.getElementById('regRol');
    const roleExplText = document.getElementById('roleExplText');

    const descripcionesRoles = {
        'CLIENTE': '<strong>Cliente:</strong> Permite ingresar al sistema, explorar el catálogo de autos disponibles y realizar compras o ventas.',
        'OPERARIO': '<strong>Operario:</strong> Permite vender vehículos, registrarse en la plataforma y ver todos los productos del inventario.',
        'ADMIN': '<strong>Administrador:</strong> Acceso completo con todos los permisos (gestión de usuarios, clientes, vehículos, servicios y ventas).'
    };

    if (regRolSelect && roleExplText) {
        regRolSelect.addEventListener('change', () => {
            const rol = regRolSelect.value;
            roleExplText.innerHTML = descripcionesRoles[rol] || descripcionesRoles['CLIENTE'];
        });
    }

    // -------------------------------------------------------------
    // 4. VALIDACIONES EN TIEMPO REAL - FORMULARIO DE REGISTRO
    // -------------------------------------------------------------
    const regUser = document.getElementById('regUsername');
    const regNombre = document.getElementById('regNombre');
    const regApellido = document.getElementById('regApellido');
    const regEmail = document.getElementById('regEmail');
    const regTelefono = document.getElementById('regTelefono');
    const regDireccion = document.getElementById('regDireccion');
    const regPassword = document.getElementById('regPassword');

    // Badges de conteo
    const badgeRegUser = document.getElementById('badgeRegUser');
    const badgeRegNombre = document.getElementById('badgeRegNombre');
    const badgeRegApellido = document.getElementById('badgeRegApellido');
    const badgeRegEmail = document.getElementById('badgeRegEmail');
    const badgeRegTelefono = document.getElementById('badgeRegTelefono');
    const badgeRegDireccion = document.getElementById('badgeRegDireccion');
    const badgeRegPass = document.getElementById('badgeRegPass');

    // Mensajes de feedback
    const msgRegUser = document.getElementById('msgRegUser');
    const msgRegNombre = document.getElementById('msgRegNombre');
    const msgRegApellido = document.getElementById('msgRegApellido');
    const msgRegEmail = document.getElementById('msgRegEmail');
    const msgRegTelefono = document.getElementById('msgRegTelefono');
    const msgRegDireccion = document.getElementById('msgRegDireccion');

    // Iconos de validación
    const iconRegUser = document.getElementById('iconRegUser');
    const iconRegNombre = document.getElementById('iconRegNombre');
    const iconRegApellido = document.getElementById('iconRegApellido');
    const iconRegEmail = document.getElementById('iconRegEmail');
    const iconRegTelefono = document.getElementById('iconRegTelefono');
    const iconRegDireccion = document.getElementById('iconRegDireccion');

    // Requisitos de contraseña
    const reqLen = document.getElementById('reqLen');
    const reqUpper = document.getElementById('reqUpper');
    const reqNumber = document.getElementById('reqNumber');
    const reqSymbol = document.getElementById('reqSymbol');

    // Píldoras de tipos de contraseña
    const typeLetters = document.getElementById('typeLetters');
    const typeNumbers = document.getElementById('typeNumbers');
    const typeAlpha = document.getElementById('typeAlpha');
    const typeSpecial = document.getElementById('typeSpecial');

    // Barra de fortaleza
    const passStrengthBar = document.getElementById('passStrengthBar');
    const passStrengthText = document.getElementById('passStrengthText');

    // Validador genérico de campo
    function validarCampo(input, badge, min, max, icon, msgEl, reglaFn, errorMsg, successMsg) {
        if (!input) return false;
        const val = input.value;
        const len = val.length;

        if (badge) {
            badge.textContent = `${len} / ${max}`;
        }

        if (len === 0) {
            input.classList.remove('is-valid', 'is-invalid');
            if (badge) badge.classList.remove('badge-valid', 'badge-invalid');
            if (icon) icon.className = 'fa validation-icon';
            if (msgEl) {
                msgEl.textContent = `Mínimo ${min} caracteres`;
                msgEl.className = 'feedback-msg';
            }
            return false;
        }

        const esValido = (len >= min && len <= max && reglaFn(val));

        if (esValido) {
            input.classList.remove('is-invalid');
            input.classList.add('is-valid');
            if (badge) {
                badge.classList.remove('badge-invalid');
                badge.classList.add('badge-valid');
            }
            if (icon) icon.className = 'fa validation-icon fa-check-circle';
            if (msgEl) {
                msgEl.textContent = successMsg || 'Dato válido';
                msgEl.className = 'feedback-msg text-success';
            }
            return true;
        } else {
            input.classList.remove('is-valid');
            input.classList.add('is-invalid');
            if (badge) {
                badge.classList.remove('badge-valid');
                badge.classList.add('badge-invalid');
            }
            if (icon) icon.className = 'fa validation-icon fa-times-circle';
            if (msgEl) {
                msgEl.textContent = errorMsg;
                msgEl.className = 'feedback-msg text-error';
            }
            return false;
        }
    }

    // Eventos en tiempo real para Usuario
    if (regUser) {
        regUser.addEventListener('input', () => {
            validarCampo(
                regUser, badgeRegUser, 3, 20, iconRegUser, msgRegUser,
                (v) => /^[a-zA-Z0-9_]+$/.test(v),
                '3 a 20 caracteres (solo letras, números y guiones bajos)',
                'Usuario disponible'
            );
        });
    }

    // Eventos en tiempo real para Nombre
    if (regNombre) {
        regNombre.addEventListener('input', () => {
            validarCampo(
                regNombre, badgeRegNombre, 2, 30, iconRegNombre, msgRegNombre,
                (v) => /^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(v),
                'Mínimo 2 letras (sin números ni caracteres especiales)',
                'Nombre válido'
            );
        });
    }

    // Eventos en tiempo real para Apellido
    if (regApellido) {
        regApellido.addEventListener('input', () => {
            validarCampo(
                regApellido, badgeRegApellido, 2, 30, iconRegApellido, msgRegApellido,
                (v) => /^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(v),
                'Mínimo 2 letras (sin números ni caracteres especiales)',
                'Apellido válido'
            );
        });
    }

    // Eventos en tiempo real para Correo
    if (regEmail) {
        regEmail.addEventListener('input', () => {
            validarCampo(
                regEmail, badgeRegEmail, 5, 50, iconRegEmail, msgRegEmail,
                (v) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v),
                'Formato de correo inválido (ej: usuario@correo.com)',
                'Correo con formato válido'
            );
        });
    }

    // Eventos en tiempo real para Teléfono
    if (regTelefono) {
        regTelefono.addEventListener('input', () => {
            validarCampo(
                regTelefono, badgeRegTelefono, 7, 15, iconRegTelefono, msgRegTelefono,
                (v) => /^[0-9+\-\s]{7,15}$/.test(v),
                'Ingrese un teléfono válido (7 a 15 dígitos)',
                'Teléfono válido'
            );
        });
    }

    // Eventos en tiempo real para Dirección / Carrera
    if (regDireccion) {
        regDireccion.addEventListener('input', () => {
            validarCampo(
                regDireccion, badgeRegDireccion, 5, 120, iconRegDireccion, msgRegDireccion,
                (v) => v.trim().length >= 5,
                'Mínimo 5 caracteres (ej: Cra. 50 #32-10)',
                'Dirección válida'
            );
        });
    }

    // -------------------------------------------------------------
    // 5. EVALUADOR EN TIEMPO REAL DE CONTRASEÑA, TIPOS Y REQUISITOS
    // -------------------------------------------------------------
    function evaluarContrasena() {
        if (!regPassword) return false;
        const val = regPassword.value;
        const len = val.length;

        if (badgeRegPass) {
            badgeRegPass.textContent = `${len} / 40 (mín. 10)`;
            if (len >= 10) {
                badgeRegPass.classList.add('badge-valid');
                badgeRegPass.classList.remove('badge-invalid');
            } else if (len > 0) {
                badgeRegPass.classList.remove('badge-valid');
                badgeRegPass.classList.add('badge-invalid');
            } else {
                badgeRegPass.classList.remove('badge-valid', 'badge-invalid');
            }
        }

        // Checklist de requisitos
        const tiene10 = len >= 10;
        const tieneMayus = /[A-Z]/.test(val);
        const tieneNum = /[0-9]/.test(val);
        const tieneSimbolo = /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?~`]/.test(val);

        function actualizarReq(elem, cumplido) {
            if (!elem) return;
            const icon = elem.querySelector('.req-icon');
            if (cumplido) {
                elem.classList.add('met');
                elem.classList.remove('unmet');
                if (icon) icon.className = 'fa fa-check-circle req-icon';
            } else {
                elem.classList.remove('met');
                elem.classList.add('unmet');
                if (icon) icon.className = 'fa fa-times-circle req-icon';
            }
        }

        actualizarReq(reqLen, tiene10);
        actualizarReq(reqUpper, tieneMayus);
        actualizarReq(reqNumber, tieneNum);
        actualizarReq(reqSymbol, tieneSimbolo);

        // Limpiar píldoras de tipos
        [typeLetters, typeNumbers, typeAlpha, typeSpecial].forEach(p => {
            if (p) p.className = 'type-pill';
        });

        if (len === 0) {
            if (passStrengthBar) {
                passStrengthBar.style.width = '0%';
                passStrengthBar.style.backgroundColor = '#e2e8f0';
            }
            if (passStrengthText) {
                passStrengthText.textContent = 'Esperando contraseña...';
                passStrengthText.style.color = '#64748b';
            }
            regPassword.classList.remove('is-valid', 'is-invalid');
            return false;
        }

        // Detección de los 4 tipos especificados por el usuario:
        // 1. Solo letras: abcdef
        // 2. Solo números: 482915
        // 3. Alfanumérica: A1b2C3
        // 4. Con símbolos: K9$mP2
        const esSoloLetras = /^[a-zA-Z]+$/.test(val);
        const esSoloNumeros = /^[0-9]+$/.test(val);
        const esAlfanumerica = /^[a-zA-Z0-9]+$/.test(val) && /[a-zA-Z]/.test(val) && /[0-9]/.test(val);
        const tieneSimbolos = tieneSimbolo;

        if (esSoloLetras) {
            if (typeLetters) typeLetters.className = 'type-pill type-letters active-type';
            if (passStrengthBar) {
                passStrengthBar.style.width = '25%';
                passStrengthBar.style.backgroundColor = '#f97316';
            }
            if (passStrengthText) {
                passStrengthText.textContent = 'Tipo: Solo letras (ej: abcdef) - Débil (faltan números, símbolos y 10 caracteres)';
                passStrengthText.style.color = '#c2410c';
            }
        } else if (esSoloNumeros) {
            if (typeNumbers) typeNumbers.className = 'type-pill type-numbers active-type';
            if (passStrengthBar) {
                passStrengthBar.style.width = '25%';
                passStrengthBar.style.backgroundColor = '#f59e0b';
            }
            if (passStrengthText) {
                passStrengthText.textContent = 'Tipo: Solo números (ej: 482915) - Débil (faltan mayúsculas y 10 caracteres)';
                passStrengthText.style.color = '#b45309';
            }
        } else if (esAlfanumerica) {
            if (typeAlpha) typeAlpha.className = 'type-pill type-alpha active-type';
            if (tiene10 && tieneMayus) {
                if (passStrengthBar) {
                    passStrengthBar.style.width = '75%';
                    passStrengthBar.style.backgroundColor = '#0284c7';
                }
                if (passStrengthText) {
                    passStrengthText.textContent = 'Tipo: Alfanumérica (ej: A1b2C3) - Buena (cumple 10 caracteres y mayúscula)';
                    passStrengthText.style.color = '#0369a1';
                }
            } else {
                if (passStrengthBar) {
                    passStrengthBar.style.width = '50%';
                    passStrengthBar.style.backgroundColor = '#eab308';
                }
                if (passStrengthText) {
                    passStrengthText.textContent = 'Tipo: Alfanumérica (ej: A1b2C3) - Media (falta alcanzar 10 caracteres o mayúscula)';
                    passStrengthText.style.color = '#a16207';
                }
            }
        } else if (tieneSimbolos) {
            if (typeSpecial) typeSpecial.className = 'type-pill type-special active-type';
            if (tiene10 && tieneMayus) {
                if (passStrengthBar) {
                    passStrengthBar.style.width = '100%';
                    passStrengthBar.style.backgroundColor = '#10b981';
                }
                if (passStrengthText) {
                    passStrengthText.textContent = 'Tipo: Con símbolos (ej: K9$mP2) - ¡Excelente seguridad y máxima protección!';
                    passStrengthText.style.color = '#047857';
                }
            } else {
                if (passStrengthBar) {
                    passStrengthBar.style.width = '65%';
                    passStrengthBar.style.backgroundColor = '#38bdf8';
                }
                if (passStrengthText) {
                    passStrengthText.textContent = 'Tipo: Con símbolos (ej: K9$mP2) - Requiere cumplir 10 caracteres y una mayúscula';
                    passStrengthText.style.color = '#0284c7';
                }
            }
        } else {
            // Caso mixto
            if (passStrengthBar) {
                passStrengthBar.style.width = '40%';
                passStrengthBar.style.backgroundColor = '#f59e0b';
            }
            if (passStrengthText) {
                passStrengthText.textContent = 'Evaluando caracteres...';
                passStrengthText.style.color = '#64748b';
            }
        }

        // Requisitos indispensables: mínimo 10 caracteres y al menos una mayúscula
        const cumpleObligatorios = tiene10 && tieneMayus;
        if (cumpleObligatorios) {
            regPassword.classList.remove('is-invalid');
            regPassword.classList.add('is-valid');
            return true;
        } else {
            regPassword.classList.remove('is-valid');
            regPassword.classList.add('is-invalid');
            return false;
        }
    }

    if (regPassword) {
        regPassword.addEventListener('input', () => {
            evaluarContrasena();
            validarConfirmacion();
        });
    }

    const regPasswordConfirm = document.getElementById('regPasswordConfirm');
    const msgPassConfirm = document.getElementById('msgPassConfirm');
    const termsCheck = document.getElementById('termsCheck');
    const msgTerms = document.getElementById('msgTerms');

    function validarConfirmacion() {
        if (!regPasswordConfirm || !regPassword) return true;
        const p1 = regPassword.value;
        const p2 = regPasswordConfirm.value;
        if (p2.length === 0) {
            regPasswordConfirm.classList.remove('is-valid', 'is-invalid');
            if (msgPassConfirm) {
                msgPassConfirm.textContent = 'Las contraseñas deben coincidir';
                msgPassConfirm.className = 'feedback-msg';
            }
            return false;
        }
        if (p1 === p2) {
            regPasswordConfirm.classList.remove('is-invalid');
            regPasswordConfirm.classList.add('is-valid');
            if (msgPassConfirm) {
                msgPassConfirm.textContent = 'Las contraseñas coinciden';
                msgPassConfirm.className = 'feedback-msg text-success';
            }
            return true;
        } else {
            regPasswordConfirm.classList.remove('is-valid');
            regPasswordConfirm.classList.add('is-invalid');
            if (msgPassConfirm) {
                msgPassConfirm.textContent = 'Las contraseñas no coinciden';
                msgPassConfirm.className = 'feedback-msg text-error';
            }
            return false;
        }
    }

    if (regPasswordConfirm) {
        regPasswordConfirm.addEventListener('input', validarConfirmacion);
    }

    if (termsCheck && msgTerms) {
        termsCheck.addEventListener('change', () => {
            msgTerms.style.display = termsCheck.checked ? 'none' : 'block';
        });
    }

    // -------------------------------------------------------------
    // 6. VALIDACIÓN EN EL ENVÍO DEL FORMULARIO DE REGISTRO
    // -------------------------------------------------------------
    const formRegister = document.getElementById('formRegister');
    if (formRegister) {
        formRegister.addEventListener('submit', (e) => {
            const vUser = validarCampo(regUser, badgeRegUser, 3, 20, iconRegUser, msgRegUser, (v) => /^[a-zA-Z0-9_]+$/.test(v), '3 a 20 caracteres (solo letras y números)', 'Válido');
            const vNom = validarCampo(regNombre, badgeRegNombre, 2, 30, iconRegNombre, msgRegNombre, (v) => /^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(v), 'Mínimo 2 letras', 'Válido');
            const vApe = validarCampo(regApellido, badgeRegApellido, 2, 30, iconRegApellido, msgRegApellido, (v) => /^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$/.test(v), 'Mínimo 2 letras', 'Válido');
            const vEmail = validarCampo(regEmail, badgeRegEmail, 5, 50, iconRegEmail, msgRegEmail, (v) => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v), 'Correo no válido', 'Válido');
            const vTel = validarCampo(regTelefono, badgeRegTelefono, 7, 15, iconRegTelefono, msgRegTelefono, (v) => /^[0-9+\-\s]{7,15}$/.test(v), 'Teléfono inválido (7 a 15 dígitos)', 'Válido');
            const vDir = validarCampo(regDireccion, badgeRegDireccion, 5, 120, iconRegDireccion, msgRegDireccion, (v) => v.trim().length >= 5, 'Ingrese su dirección o carrera', 'Válido');
            const vPass = evaluarContrasena();
            const vConfirm = validarConfirmacion();
            const vTerms = termsCheck ? termsCheck.checked : false;

            if (msgTerms) {
                msgTerms.style.display = vTerms ? 'none' : 'block';
            }

            if (!vUser || !vNom || !vApe || !vEmail || !vTel || !vDir || !vPass || !vConfirm || !vTerms) {
                e.preventDefault();
                e.stopPropagation();

                // Foco en el primer campo inválido
                if (!vUser && regUser) regUser.focus();
                else if (!vNom && regNombre) regNombre.focus();
                else if (!vApe && regApellido) regApellido.focus();
                else if (!vEmail && regEmail) regEmail.focus();
                else if (!vTel && regTelefono) regTelefono.focus();
                else if (!vDir && regDireccion) regDireccion.focus();
                else if (!vPass && regPassword) regPassword.focus();
                else if (!vConfirm && regPasswordConfirm) regPasswordConfirm.focus();
                else if (!vTerms && termsCheck) termsCheck.focus();
            }
        });
    }

    // -------------------------------------------------------------
    // 7. VALIDACIONES EN TIEMPO REAL - FORMULARIO DE LOGIN
    // -------------------------------------------------------------
    const logUser = document.getElementById('logUser');
    const logPass = document.getElementById('logPass');
    const badgeLogUser = document.getElementById('badgeLogUser');
    const badgeLogPass = document.getElementById('badgeLogPass');
    const msgLogUser = document.getElementById('msgLogUser');
    const msgLogPass = document.getElementById('msgLogPass');
    const iconLogUser = document.getElementById('iconLogUser');

    if (logUser) {
        logUser.addEventListener('input', () => {
            const len = logUser.value.length;
            if (badgeLogUser) badgeLogUser.textContent = `${len} / 25`;
            if (len >= 3) {
                logUser.classList.remove('is-invalid');
                logUser.classList.add('is-valid');
                if (iconLogUser) iconLogUser.className = 'fa validation-icon fa-check-circle';
                if (msgLogUser) msgLogUser.textContent = '';
            } else if (len > 0) {
                logUser.classList.remove('is-valid');
                logUser.classList.add('is-invalid');
                if (iconLogUser) iconLogUser.className = 'fa validation-icon fa-times-circle';
                if (msgLogUser) {
                    msgLogUser.textContent = 'Mínimo 3 caracteres';
                    msgLogUser.className = 'feedback-msg text-error';
                }
            } else {
                logUser.classList.remove('is-valid', 'is-invalid');
                if (iconLogUser) iconLogUser.className = 'fa validation-icon';
                if (msgLogUser) msgLogUser.textContent = '';
            }
        });
    }

    if (logPass) {
        logPass.addEventListener('input', () => {
            const len = logPass.value.length;
            if (badgeLogPass) badgeLogPass.textContent = `${len} / 40`;
            if (len > 0) {
                logPass.classList.remove('is-invalid');
                if (msgLogPass) msgLogPass.textContent = '';
            }
        });
    }

    const formLogin = document.getElementById('formLogin');
    if (formLogin) {
        formLogin.addEventListener('submit', (e) => {
            let valido = true;
            if (logUser && logUser.value.trim().length < 3) {
                valido = false;
                logUser.classList.add('is-invalid');
                if (msgLogUser) {
                    msgLogUser.textContent = 'Por favor ingrese su usuario (mínimo 3 caracteres)';
                    msgLogUser.className = 'feedback-msg text-error';
                }
                logUser.focus();
            }
            if (logPass && logPass.value.length === 0) {
                valido = false;
                logPass.classList.add('is-invalid');
                if (msgLogPass) {
                    msgLogPass.textContent = 'Por favor ingrese su contraseña';
                    msgLogPass.className = 'feedback-msg text-error';
                }
                if (valido && logPass) logPass.focus();
            }
            if (!valido) {
                e.preventDefault();
                e.stopPropagation();
            }
        });
    }

    // -------------------------------------------------------------
    // 8. SIDEBAR LEFT TOGGLE EN RESPONSIVE / MÓVILES
    // -------------------------------------------------------------
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebarLeft = document.getElementById('sidebarLeft');
    const sidebarBackdrop = document.getElementById('sidebarBackdrop');

    if (sidebarToggle && sidebarLeft) {
        sidebarToggle.addEventListener('click', () => {
            sidebarLeft.classList.toggle('sidebar-open');
            if (sidebarBackdrop) {
                sidebarBackdrop.classList.toggle('active');
            }
        });
    }

    if (sidebarBackdrop && sidebarLeft) {
        sidebarBackdrop.addEventListener('click', () => {
            sidebarLeft.classList.remove('sidebar-open');
            sidebarBackdrop.classList.remove('active');
        });
    }

});
