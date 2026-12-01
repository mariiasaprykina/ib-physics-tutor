const RulerPhysics = Object.freeze({

    parallax(distance, angle) {
        return distance *
            Math.tan(angle * Math.PI / 180);
    },

    apparentReading(trueReading, distance, angle) {
        return trueReading +
            this.parallax(distance, angle);
    },

    projectEdge(x, h, eyeX, eyeHeight) {

        if (h < 0 || eyeHeight <= h) {
            throw new Error(
                "Observer must be above the object"
            );
        }

        return x +
            h * (x - eyeX) / (eyeHeight - h);
    },

    viewingAngle(x, h, eyeX, eyeHeight) {

        if (eyeHeight <= h) {
            throw new Error("Invalid geometry");
        }

        return Math.atan2(
            x - eyeX,
            eyeHeight - h
        ) * 180 / Math.PI;
    },

    roundedReading(reading, division) {

        if (division <= 0) {
            throw new Error("Invalid scale division");
        }

        return Math.round(
            reading / division
        ) * division;
    },

    readingUncertainty(division) {
        return division / 2;
    },

    lengthUncertainty(division) {
        return division;
    },

    measuredLength(firstReading, secondReading) {
        return secondReading - firstReading;
    },

    percentageUncertainty(length, uncertainty) {

        if (length === 0) {
            return null;
        }

        return 100 * uncertainty /
            Math.abs(length);
    },

    measureObject({
        x1,
        x2,
        h,
        eyeX,
        eyeHeight,
        division
    }) {

        if (x2 <= x1) {
            throw new Error("Invalid object length");
        }

        const apparent1 = this.projectEdge(
            x1, h, eyeX, eyeHeight
        );

        const apparent2 = this.projectEdge(
            x2, h, eyeX, eyeHeight
        );

        const reading1 = this.roundedReading(
            apparent1, division
        );

        const reading2 = this.roundedReading(
            apparent2, division
        );

        const trueLength = x2 - x1;

        const apparentLength =
            apparent2 - apparent1;

        const measuredLength =
            reading2 - reading1;

        const uncertainty =
            this.lengthUncertainty(division);

        return {
            trueLength,
            apparent1,
            apparent2,
            apparentLength,
            reading1,
            reading2,
            measuredLength,

            angle1: this.viewingAngle(
                x1, h, eyeX, eyeHeight
            ),

            angle2: this.viewingAngle(
                x2, h, eyeX, eyeHeight
            ),

            parallax1: apparent1 - x1,
            parallax2: apparent2 - x2,

            parallaxLengthError:
                apparentLength - trueLength,

            roundingError:
                measuredLength - apparentLength,

            totalError:
                measuredLength - trueLength,

            readingUncertainty:
                this.readingUncertainty(division),

            lengthUncertainty: uncertainty,

            percentageUncertainty:
                this.percentageUncertainty(
                    measuredLength,
                    uncertainty
                )
        };
    }

});
