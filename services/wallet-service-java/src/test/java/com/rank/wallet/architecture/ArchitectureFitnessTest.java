package com.rank.wallet.architecture;

import com.tngtech.archunit.core.domain.JavaClasses;
import com.tngtech.archunit.core.importer.ClassFileImporter;
import com.tngtech.archunit.core.importer.ImportOption;
import org.junit.jupiter.api.Test;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.fields;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

class ArchitectureFitnessTest {

    private final JavaClasses classes = new ClassFileImporter()
            .withImportOption(ImportOption.Predefined.DO_NOT_INCLUDE_TESTS)
            .importPackages("com.rank.wallet");

    @Test
    void controllersMustNotAccessRepositoriesDirectly() {
        noClasses()
                .that().resideInAPackage("..api..")
                .should().dependOnClassesThat().resideInAPackage("..infrastructure..")
                .check(classes);
    }

    @Test
    void domainAndApplicationMustNotUseFloatingPointTypes() {
        fields()
                .that().areDeclaredInClassesThat().resideInAnyPackage("..domain..", "..application..")
                .should().notHaveRawType(double.class)
                .andShould().notHaveRawType(Double.class)
                .andShould().notHaveRawType(float.class)
                .andShould().notHaveRawType(Float.class)
                .check(classes);
    }
}
